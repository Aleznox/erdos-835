"""Exact rational extensions for a classified five-block family and probes.

Needs the local four-block artifacts documented in FOUR_BLOCKS.md, NumPy,
SciPy and the repository's quad.py. A floating LP proposes a basic solution;
all reported feasibility is then checked with Fraction arithmetic.
"""
from fractions import Fraction as F
from itertools import combinations, permutations
from math import comb, factorial, prod

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix

import quad as Q
import moment_swap_clique
from verify4 import meta, v

K = 16
q = K + 1


def set_partitions(items):
    """Yield each set partition once as a tuple of integer bitmasks."""
    if not items:
        yield ()
        return
    first = items[0]
    for tail in set_partitions(items[1:]):
        yield (1 << first,) + tail
        for i, block in enumerate(tail):
            yield tail[:i] + (block | (1 << first),) + tail[i + 1:]


def orbit(t):
    return factorial(2 * K) // prod(factorial(x) for x in t)


def project(t, slots):
    out = [0] * (1 << len(slots))
    for mask, count in enumerate(t):
        small = sum(((mask >> old) & 1) << new
                    for new, old in enumerate(slots))
        out[small] += count
    return tuple(out)


def canonical(t):
    return min(tuple(g(t)) for g in Q.G4)


FOUR_COUNTS = {canonical(tuple(raw)): v[i]
               for i, (_, _, raw) in meta.items()}


def four_count(t):
    count = FOUR_COUNTS.get(canonical(t))
    if count is not None:
        return count
    # Repeated or adjacent slots reduce exactly to a triple or zero.
    distances = {
        (i, j): sum(n for mask, n in enumerate(t)
                    if (mask >> i) & 1 and not ((mask >> j) & 1))
        for i, j in combinations(range(4), 2)
    }
    folded = {pair: min(d, K - d) for pair, d in distances.items()}
    if min(folded.values()) == 1:
        return 0
    assert min(folded.values()) == 0
    pair, d = next((pair, distances[pair]) for pair in distances
                   if distances[pair] in (0, K))
    bit = 1 << pair[0]
    triple = tuple(t[mask] + t[mask | bit]
                   for mask in range(16) if not mask & bit)
    return Q.triple(triple)


def local_law(t):
    """Copy the exact 15-partition construction used by check_type."""
    labels = (0, 1, 2, 3)
    f2 = {pair: q * F(1 + K * F(
        (-1) ** sum(n for mask, n in enumerate(t)
                    if (mask >> pair[0]) & 1 and not ((mask >> pair[1]) & 1)),
        comb(K, sum(n for mask, n in enumerate(t)
                    if (mask >> pair[0]) & 1 and not ((mask >> pair[1]) & 1))))
        , q * q) for pair in combinations(labels, 2)}
    f3 = {triple: q * F(Q.triple(project(t, triple)),
                            orbit(project(t, triple)))
          for triple in combinations(labels, 3)}
    f4 = q * F(four_count(t), orbit(t))

    matchings = []
    for a, b in combinations(labels, 2):
        rest = tuple(x for x in labels if x not in (a, b))
        pairs = frozenset((frozenset((a, b)), frozenset(rest)))
        if pairs not in matchings:
            matchings.append(pairs)
    upper = []
    for matching in matchings:
        bounds = []
        for pair_set in matching:
            pair = tuple(sorted(pair_set))
            i, j = pair
            terms = [f3[tuple(sorted((i, j, x)))]
                     for x in labels if x not in pair_set]
            bounds.append(f2[pair] - sum(terms) + 2 * f4)
        upper.append(min(bounds))
    target = max(3 * f4,
                 sum(f2.values()) - 2 * sum(f3.values()) + 6 * f4 - 1)
    z_values = [f4] * 3
    remaining = target - sum(z_values)
    for i, bound in enumerate(upper):
        increase = min(remaining, bound - f4)
        z_values[i] += increase
        remaining -= increase
    assert remaining == 0
    z = dict(zip(matchings, z_values))

    masses = {}
    masses[(15,)] = f4
    for singleton in labels:
        triple = tuple(x for x in labels if x != singleton)
        masses[tuple(sorted((sum(1 << x for x in triple), 1 << singleton)))] = f3[triple] - f4
    for matching in matchings:
        blocks = tuple(sorted((sum(1 << x for x in block) for block in matching)))
        masses[blocks] = z[matching] - f4
    for pair in combinations(labels, 2):
        pair_mask = sum(1 << x for x in pair)
        matching = next(m for m in matchings if frozenset(pair) in m)
        other = tuple(x for x in labels if x not in pair)
        p = (f2[pair] - f3[tuple(sorted((*pair, other[0])))]
             - f3[tuple(sorted((*pair, other[1])))] + 2 * f4 - z[matching])
        masses[tuple(sorted((pair_mask, 1 << other[0], 1 << other[1])))] = p
    masses[(1, 2, 4, 8)] = 1 - sum(masses.values())
    assert len(masses) == 15 and min(masses.values()) >= 0
    assert sum(masses.values()) == 1
    for subset, expected in [*f2.items(), *f3.items(), ((0, 1, 2, 3), f4)]:
        mask = sum(1 << x for x in subset)
        actual = sum(mass for partition, mass in masses.items()
                     if any(block & mask == mask for block in partition))
        assert actual == expected, (t, subset, actual, expected)
    return masses


def membership_type(blocks):
    t = [0] * 16
    for point in range(32):
        pattern = sum(((block >> point) & 1) << slot
                      for slot, block in enumerate(blocks))
        t[pattern] += 1
    return tuple(t)


def restrict_partition(partition, face):
    """Restrict a 5-label partition to a 4-label face; return sorted masks."""
    out = []
    for block in partition:
        restricted = sum(1 << new for new, old in enumerate(face)
                         if block & (1 << old))
        if restricted:
            out.append(restricted)
    return tuple(sorted(out))


def five_block_configurations(base):
    """Classify two B-neighbour leaves for all A-neighbour choices C."""
    centre = base ^ (1 << 0) ^ (1 << 16)
    family_specs = ((0, 17, 16), (1, 16, 16), (1, 17, 41))
    family_counts = []
    for family, (removed, added, expected_orbits) in enumerate(family_specs, 1):
        third = base ^ (1 << removed) ^ (1 << added)
        # B-neighbour exchanges (a,b), excluding leaves A and C.
        edges = [(a, b) for a in range(1, 17)
                 for b in (0, *range(17, 32))
                 if centre ^ (1 << a) ^ (1 << b) not in (base, third)]
        fixed_left = {16} | ({removed} if removed in range(1, 16) else set())
        fixed_right = {0} | ({added} if added in range(17, 32) else set())

        def orbit_key(pair):
            # After fixing A,B,C, the remaining 14 points on each side
            # are independently permutable. Encode endpoint equalities.
            encodings = []
            for order in (pair, pair[::-1]):
                left_labels = {}
                right_labels = {}
                encoded = []
                for a, b in order:
                    left = (('fixed', a) if a in fixed_left else
                            ('free', left_labels.setdefault(a, len(left_labels))))
                    right = (('fixed', b) if b in fixed_right else
                             ('free', right_labels.setdefault(b, len(right_labels))))
                    encoded.append((left, right))
                encodings.append(tuple(encoded))
            return min(encodings)

        representatives = {}
        orbit_sizes = {}
        for first, second in combinations(edges, 2):
            key = orbit_key((first, second))
            representatives.setdefault(key, (first, second))
            orbit_sizes[key] = orbit_sizes.get(key, 0) + 1
        assert sum(orbit_sizes.values()) == comb(len(edges), 2)
        assert len(representatives) == expected_orbits
        family_counts.append((len(edges), len(representatives)))
        for pair in representatives.values():
            leaves = [centre ^ (1 << a) ^ (1 << b) for a, b in pair]
            yield (family, pair, [base, centre, third, *leaves])
    assert family_counts == [(254, 16), (254, 16), (255, 41)]
    assert sum(comb(count, 2) for count, _ in family_counts) == 96647


def six_block_configurations(base):
    """All triples of B-neighbour leaves for the three A,B,C types."""
    centre = base ^ (1 << 0) ^ (1 << 16)
    family_specs = ((0, 17, 254, 56), (1, 16, 254, 56),
                    (1, 17, 255, 177))
    family_counts = []
    for family, (removed, added, full_edges, expected_orbits) in enumerate(
            family_specs, 1):
        third = base ^ (1 << removed) ^ (1 << added)
        fixed_left = {16} | ({removed} if removed in range(1, 16) else set())
        fixed_right = {0} | ({added} if added in range(17, 32) else set())
        free_left = [x for x in range(1, 17) if x not in fixed_left][:3]
        free_right = [x for x in range(17, 32) if x not in fixed_right][:3]
        left = sorted(fixed_left | set(free_left))
        right = sorted(fixed_right | set(free_right))
        edges = [(a, b) for a in left for b in right
                 if centre ^ (1 << a) ^ (1 << b) not in (base, third)]

        def orbit_key(triple):
            encodings = []
            for order in permutations(triple):
                left_labels = {}
                right_labels = {}
                encoded = []
                for a, b in order:
                    left = (('fixed', a) if a in fixed_left else
                            ('free', left_labels.setdefault(a, len(left_labels))))
                    right = (('fixed', b) if b in fixed_right else
                             ('free', right_labels.setdefault(b, len(right_labels))))
                    encoded.append((left, right))
                encodings.append(tuple(encoded))
            return min(encodings)

        representatives = {}
        for triple in combinations(edges, 3):
            representatives.setdefault(orbit_key(triple), triple)

        def full_orbit_size(triple):
            used_left = sorted({a for a, _ in triple if a not in fixed_left})
            used_right = sorted({b for _, b in triple if b not in fixed_right})
            base_set = set(triple)
            automorphisms = 0
            for lp in permutations(used_left):
                left_map = dict(zip(used_left, lp))
                for rp in permutations(used_right):
                    right_map = dict(zip(used_right, rp))
                    moved = {(left_map.get(a, a), right_map.get(b, b))
                             for a, b in triple}
                    automorphisms += moved == base_set
            left_capacity = 15 - int(removed in range(1, 16))
            right_capacity = 15 - int(added in range(17, 32))
            left_injections = factorial(left_capacity) // factorial(
                left_capacity - len(used_left))
            right_injections = factorial(right_capacity) // factorial(
                right_capacity - len(used_right))
            return left_injections * right_injections // automorphisms

        assert len(representatives) == expected_orbits
        assert sum(full_orbit_size(rep) for rep in representatives.values()) == comb(
            full_edges, 3)
        family_counts.append((len(edges), len(representatives)))
        for triple in representatives.values():
            leaves = [centre ^ (1 << a) ^ (1 << b) for a, b in triple]
            yield family, triple, [base, centre, base ^ (1 << removed)
                                   ^ (1 << added), *leaves]
    assert family_counts[0][1] == 56 and family_counts[1][1] == 56
    assert family_counts[2][1] == 177


def seven_block_configurations(base):
    """All four-leaf sets for the three A,B,C types, modulo stabilizers."""
    centre = base ^ (1 << 0) ^ (1 << 16)
    family_specs = ((0, 17, 28, 254, 194), (1, 16, 28, 254, 194),
                    (1, 17, 35, 255, 706))
    family_counts = []
    for family, (removed, added, reduced_edges, full_edges,
                 expected_orbits) in enumerate(
            family_specs, 1):
        third = base ^ (1 << removed) ^ (1 << added)
        fixed_left = {16} | ({removed} if removed in range(1, 16) else set())
        fixed_right = {0} | ({added} if added in range(17, 32) else set())
        free_left = [x for x in range(1, 16) if x not in fixed_left][:4]
        free_right = [x for x in range(17, 32) if x not in fixed_right][:4]
        left = sorted(fixed_left | set(free_left))
        right = sorted(fixed_right | set(free_right))
        edges = [(a, b) for a in left for b in right
                 if centre ^ (1 << a) ^ (1 << b) not in (base, third)]

        def orbit_key(four_edges):
            encodings = []
            for order in permutations(four_edges):
                left_labels = {}
                right_labels = {}
                encoded = []
                for a, b in order:
                    lvalue = (('fixed', a) if a in fixed_left else
                              ('free', left_labels.setdefault(a, len(left_labels))))
                    rvalue = (('fixed', b) if b in fixed_right else
                              ('free', right_labels.setdefault(b, len(right_labels))))
                    encoded.append((lvalue, rvalue))
                encodings.append(tuple(encoded))
            return min(encodings)

        representatives = {}
        orbit_sizes = {}
        for four_edges in combinations(edges, 4):
            key = orbit_key(four_edges)
            representatives.setdefault(key, four_edges)
            orbit_sizes[key] = orbit_sizes.get(key, 0) + 1

        def full_orbit_size(four_edges):
            used_left = sorted({a for a, _ in four_edges if a not in fixed_left})
            used_right = sorted({b for _, b in four_edges if b not in fixed_right})
            base_set = set(four_edges)
            automorphisms = 0
            for lp in permutations(used_left):
                left_map = dict(zip(used_left, lp))
                for rp in permutations(used_right):
                    right_map = dict(zip(used_right, rp))
                    moved = {(left_map.get(a, a), right_map.get(b, b))
                             for a, b in four_edges}
                    automorphisms += moved == base_set
            left_capacity = 15 - int(removed in range(1, 16))
            right_capacity = 15 - int(added in range(17, 32))
            left_injections = factorial(left_capacity) // factorial(
                left_capacity - len(used_left))
            right_injections = factorial(right_capacity) // factorial(
                right_capacity - len(used_right))
            return left_injections * right_injections // automorphisms

        assert len(edges) == reduced_edges
        assert len(representatives) == expected_orbits
        assert sum(full_orbit_size(rep) for rep in representatives.values()) == comb(
            full_edges, 4)
        family_counts.append((len(edges), len(representatives)))
        for four_edges in representatives.values():
            leaves = [centre ^ (1 << a) ^ (1 << b) for a, b in four_edges]
            yield family, four_edges, [base, centre, third, *leaves]
    assert family_counts == [(28, 194), (28, 194), (35, 706)]


def main():
    # Verify the exact joint law used for every star-contained case first.
    moment_swap_clique.main()
    base = sum(1 << point for point in range(16))
    columns = list(set_partitions(range(5)))
    assert len(columns) == 52
    results = []
    contained_count = 0
    orbit_count = 0
    possible_centres = [base] + [
        base ^ (1 << a) ^ (1 << b)
        for a in range(16) for b in range(16, 32)]
    assert len(possible_centres) == 257
    for case, (family, pair, blocks) in enumerate(
            five_block_configurations(base), 1):
        orbit_count += 1
        assert len(set(blocks)) == 5
        contained_in_star = any(
            all(sum((centre >> point & 1) != (block >> point & 1)
                    for point in range(32)) // 2 <= 1 for block in blocks)
            for centre in possible_centres)
        if contained_in_star:
            contained_count += 1
            continue
        equations = [[F(1)] * len(columns)]
        rhs = [F(1)]
        for face in combinations(range(5), 4):
            law = local_law(membership_type([blocks[i] for i in face]))
            for face_partition, target in law.items():
                row = [F(restrict_partition(p, face) == face_partition)
                       for p in columns]
                equations.append(row)
                rhs.append(target)
        assert len(rhs) == 76  # normalization and 5 x 15 local masses
        A = np.array([[float(x) for x in row] for row in equations])
        b = np.array([float(x) for x in rhs])
        result = linprog(np.zeros(len(columns)), A_eq=A, b_eq=b,
                         bounds=(0, None), method="highs")
        if not result.success:
            # Exact Farkas alternative: A^T y >= 0 and b^T y = -1.
            separator = linprog(np.zeros(len(rhs)), A_ub=-A.T,
                                b_ub=np.zeros(len(columns)),
                                A_eq=np.array([b]), b_eq=np.array([-1.0]),
                                bounds=[(None, None)] * len(rhs), method="highs")
            if not separator.success:
                raise RuntimeError(f"case {case}: numerical infeasibility only")
            y = [F(float(z)).limit_denominator(10**9)
                 for z in separator.x]
            exact = (sum(target * coeff for target, coeff in zip(rhs, y)) == -1
                     and all(sum(row[j] * y[i]
                                 for i, row in enumerate(equations)) >= 0
                             for j in range(len(columns))))
            if not exact:
                raise RuntimeError(f"case {case}: Farkas rationalization failed")
            results.append((case, family, pair, "INFEASIBLE_EXACT",
                            sum(z != 0 for z in y),
                            max(z.denominator for z in y)))
            continue
        candidate = [F(float(x)).limit_denominator(10**9)
                     for x in result.x]
        exact = (all(x >= 0 for x in candidate)
                 and all(sum(a * x for a, x in zip(row, candidate)) == target
                         for row, target in zip(equations, rhs)))
        if not exact:
            raise RuntimeError(f"case {case}: LP point did not rationalize exactly")
        results.append((case, family, pair, "FEASIBLE_EXACT",
                        sum(x > 0 for x in candidate),
                        max(x.denominator for x in candidate)))
    assert orbit_count == 73 and contained_count == 52
    assert len(results) == 21
    assert sum(result[1] == 3 for result in results) == 21
    print("leaf_pairs=96647 stabilizer_orbits=", orbit_count,
          "centres_checked_per_orbit=257",
          "contained_in_17_star=", contained_count,
          "outside_star=", len(results))
    print("faces_per_case=5 local_masses_per_case=75 variables=52")
    for result in results:
        print("case family pair status support_or_certificate_terms max_denominator:",
              *result)
    print("feasible_exact=", sum(result[3] == "FEASIBLE_EXACT"
                                for result in results),
          "infeasible_exact=", sum(result[3] == "INFEASIBLE_EXACT"
                                    for result in results))

    six_columns = list(set_partitions(range(6)))
    assert len(six_columns) == 203
    six_results = []
    six_star_count = 0
    six_orbit_count = 0
    for family, triple, blocks in six_block_configurations(base):
        six_orbit_count += 1
        contained_in_star = any(
            all(sum((centre >> point & 1) != (block >> point & 1)
                    for point in range(32)) // 2 <= 1 for block in blocks)
            for centre in possible_centres)
        if contained_in_star:
            six_star_count += 1
            continue
        equations = [[F(1)] * len(six_columns)]
        rhs = [F(1)]
        for face in combinations(range(6), 4):
            law = local_law(membership_type([blocks[i] for i in face]))
            for face_partition, target in law.items():
                equations.append([
                    F(restrict_partition(partition, face) == face_partition)
                    for partition in six_columns])
                rhs.append(target)
        assert len(rhs) == 226  # normalization and 15 x 15 local masses
        A = np.array([[float(x) for x in row] for row in equations])
        b = np.array([float(x) for x in rhs])
        result = linprog(np.zeros(len(six_columns)), A_eq=A, b_eq=b,
                         bounds=(0, None), method="highs")
        if not result.success:
            separator = linprog(
                np.zeros(len(rhs)), A_ub=-A.T,
                b_ub=np.zeros(len(six_columns)), A_eq=np.array([b]),
                b_eq=np.array([-1.0]), bounds=[(None, None)] * len(rhs),
                method="highs")
            if not separator.success:
                raise RuntimeError("six-block numerical infeasibility only")
            y = [F(float(z)).limit_denominator(10**9)
                 for z in separator.x]
            exact = (sum(target * coeff for target, coeff in zip(rhs, y)) == -1
                     and all(sum(row[j] * y[i]
                                 for i, row in enumerate(equations)) >= 0
                             for j in range(len(six_columns))))
            if not exact:
                raise RuntimeError("six-block Farkas rationalization failed")
            six_results.append(("INFEASIBLE_EXACT", sum(z != 0 for z in y),
                                max(z.denominator for z in y)))
            continue
        candidate = [F(float(x)).limit_denominator(10**9)
                     for x in result.x]
        exact = (all(x >= 0 for x in candidate)
                 and all(sum(a * x for a, x in zip(row, candidate)) == target
                         for row, target in zip(equations, rhs)))
        if not exact:
            raise RuntimeError("six-block LP point did not rationalize exactly")
        six_results.append(("FEASIBLE_EXACT", sum(x > 0 for x in candidate),
                            max(x.denominator for x in candidate)))
    assert six_orbit_count == 289 and six_star_count == 144
    assert len(six_results) == 145
    print("leaf_triples=8129143 six_block_orbits=", six_orbit_count,
          "contained_in_17_star=", six_star_count,
          "outside_star=", len(six_results))
    print("faces_per_case=15 local_masses_per_case=225 variables=203",
          "feasible_exact=", sum(x[0] == "FEASIBLE_EXACT" for x in six_results),
          "infeasible_exact=", sum(x[0] == "INFEASIBLE_EXACT" for x in six_results),
          "support_range=", (min(x[1] for x in six_results),
                             max(x[1] for x in six_results)),
          "max_denominator=", max(x[2] for x in six_results))

    seven_columns = list(set_partitions(range(7)))
    assert len(seven_columns) == 877
    seven_results = []
    seven_star_count = 0
    seven_orbit_count = 0
    for family, four_edges, blocks in seven_block_configurations(base):
        seven_orbit_count += 1
        contained_in_star = any(
            all(sum((centre >> point & 1) != (block >> point & 1)
                    for point in range(32)) // 2 <= 1 for block in blocks)
            for centre in possible_centres)
        if contained_in_star:
            seven_star_count += 1
            continue
        equations = [None]
        rhs = [F(1)]
        for face in combinations(range(7), 4):
            law = local_law(membership_type([blocks[i] for i in face]))
            for face_partition, target in law.items():
                equations.append(tuple(
                    j for j, partition in enumerate(seven_columns)
                    if restrict_partition(partition, face) == face_partition))
                rhs.append(target)
        assert len(rhs) == 526
        A = lil_matrix((len(equations), len(seven_columns)), dtype=float)
        A[0, :] = 1.0
        for i, columns in enumerate(equations[1:], 1):
            A[i, list(columns)] = 1.0
        A = A.tocsr()
        b = np.array([float(x) for x in rhs])
        result = linprog(np.zeros(len(seven_columns)), A_eq=A, b_eq=b,
                         bounds=(0, None), method="highs")
        if not result.success:
            separator = linprog(
                np.zeros(len(rhs)), A_ub=-A.T,
                b_ub=np.zeros(len(seven_columns)), A_eq=np.array([b]),
                b_eq=np.array([-1.0]), bounds=[(None, None)] * len(rhs),
                method="highs")
            if not separator.success:
                raise RuntimeError("seven-block numerical infeasibility only")
            y = [F(float(z)).limit_denominator(10**9)
                 for z in separator.x]
            exact = (sum(target * coeff for target, coeff in zip(rhs, y)) == -1
                     and all(y[0] + sum(y[i] for i, columns in
                                       enumerate(equations[1:], 1)
                                       if j in columns) >= 0
                             for j in range(len(seven_columns))))
            if not exact:
                raise RuntimeError("seven-block Farkas rationalization failed")
            seven_results.append(("INFEASIBLE_EXACT", sum(z != 0 for z in y),
                                  max(z.denominator for z in y)))
            continue
        candidate = [F(float(x)).limit_denominator(10**9)
                     for x in result.x]
        exact = (all(x >= 0 for x in candidate)
                 and sum(candidate) == rhs[0]
                 and all(sum(candidate[j] for j in columns) == target
                         for columns, target in zip(equations[1:], rhs[1:])))
        if not exact:
            raise RuntimeError("seven-block LP point did not rationalize exactly")
        seven_results.append(("FEASIBLE_EXACT", sum(x > 0 for x in candidate),
                              max(x.denominator for x in candidate)))
    assert seven_orbit_count == 1094 and seven_star_count == 432
    assert len(seven_results) == 662
    print("leaf_quadruples=", 2 * comb(254, 4) + comb(255, 4),
          "seven_block_orbits=", seven_orbit_count,
          "contained_in_17_star=", seven_star_count,
          "outside_star=", len(seven_results))
    print("faces_per_case=35 local_masses_per_case=525 variables=877",
          "feasible_exact=", sum(x[0] == "FEASIBLE_EXACT" for x in seven_results),
          "infeasible_exact=", sum(x[0] == "INFEASIBLE_EXACT" for x in seven_results),
          "support_range=", (min(x[1] for x in seven_results),
                             max(x[1] for x in seven_results)),
          "max_denominator=", max(x[2] for x in seven_results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
