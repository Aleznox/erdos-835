"""Exact rational extension test for one explicit five-block configuration.

Needs the local four-block artifacts documented in FOUR_BLOCKS.md, NumPy,
SciPy and the repository's quad.py. A floating LP proposes a basic solution;
all reported feasibility is then checked with Fraction arithmetic.
"""
from fractions import Fraction as F
from itertools import combinations
from math import comb, factorial, prod

import numpy as np
from scipy.optimize import linprog

import quad as Q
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


def main():
    Q.setup(K)
    # Two adjacent centres, with leaves chosen so the five blocks are not
    # all members of one 17-block star.
    base = sum(1 << point for point in range(16))
    centre = base ^ (1 << 0) ^ (1 << 16)
    blocks = [base, centre,
              base ^ (1 << 1) ^ (1 << 17),
              centre ^ (1 << 2) ^ (1 << 18),
              centre ^ (1 << 3) ^ (1 << 19)]
    distances = [[sum((blocks[i] >> point & 1) != (blocks[j] >> point & 1)
                      for point in range(32)) // 2
                  for j in range(5)] for i in range(5)]
    assert not any(all(distances[i][j] == 1 for j in range(5) if j != i)
                   for i in range(5))
    columns = list(set_partitions(range(5)))
    assert len(columns) == 52
    equations = [[F(1)] * len(columns)]
    rhs = [F(1)]
    for face in combinations(range(5), 4):
        law = local_law(membership_type([blocks[i] for i in face]))
        for face_partition, target in law.items():
            row = [F(restrict_partition(p, face) == face_partition)
                   for p in columns]
            equations.append(row)
            rhs.append(target)
    A = np.array([[float(x) for x in row] for row in equations])
    b = np.array([float(x) for x in rhs])
    result = linprog(np.zeros(len(columns)), A_eq=A, b_eq=b,
                     bounds=(0, None), method="highs")
    print("five blocks=", [f"0x{x:08x}" for x in blocks])
    print("distance-one star centre among selected blocks=NONE")
    print("faces=5 local_partition_masses=75 variables=52")
    print("floating_lp_status=", result.message)
    if not result.success:
        # Farkas alternative: find y with A^T y >= 0 and b^T y = -1.
        separator = linprog(np.zeros(len(rhs)), A_ub=-A.T,
                            b_ub=np.zeros(len(columns)),
                            A_eq=np.array([b]), b_eq=np.array([-1.0]),
                            bounds=[(None, None)] * len(rhs), method="highs")
        if not separator.success:
            print("Numerical infeasibility; no Farkas separator found.")
            return 2
        y = [F(float(z)).limit_denominator(10**9) for z in separator.x]
        exact = (sum(target * coeff for target, coeff in zip(rhs, y)) == -1
                 and all(sum(row[j] * y[i] for i, row in enumerate(equations)) >= 0
                         for j in range(len(columns))))
        if not exact:
            print("Numerical infeasibility; rational Farkas check failed.")
            return 3
        print("exact_farkas_certificate=YES")
        print("certificate_terms=", sum(z != 0 for z in y))
        print("max_denominator=", max(z.denominator for z in y))
        for i, coeff in enumerate(y):
            if coeff:
                print("row", i, "coefficient", coeff, "rhs", rhs[i])
        return 0
    candidate = [F(float(x)).limit_denominator(10**9) for x in result.x]
    exact = (all(x >= 0 for x in candidate)
             and all(sum(a * x for a, x in zip(row, candidate)) == target
                     for row, target in zip(equations, rhs)))
    if not exact:
        print("LP point did not rationalize exactly; no conclusion.")
        return 3
    print("exact_rational_extension=YES")
    print("support=", sum(x > 0 for x in candidate))
    print("max_denominator=", max(x.denominator for x in candidate))
    for partition, mass in zip(columns, candidate):
        if mass:
            print(partition, mass)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
