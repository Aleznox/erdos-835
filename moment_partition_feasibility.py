"""Check four-slot colour-partition feasibility from monochrome moments."""

from fractions import Fraction as F
from itertools import combinations
from math import comb, factorial, prod

import quad as Q
from verify4 import meta, v


K = 16
q = K + 1
ALL = (0, 1, 2, 3)


def orbit(t):
    return factorial(2 * K) // prod(factorial(x) for x in t)


def project(t, slots):
    out = [0] * (1 << len(slots))
    for mask, count in enumerate(t):
        small = sum(((mask >> old) & 1) << new for new, old in enumerate(slots))
        out[small] += count
    return tuple(out)


def pair_equal_moment(t, i, j):
    d = sum(count for mask, count in enumerate(t)
            if (mask >> i) & 1 and not ((mask >> j) & 1))
    kernel = F((-1) ** d, comb(K, d))
    return F(1 + K * kernel, q * q)


def triple_equal_moment(t, slots):
    u = project(t, slots)
    return F(Q.triple(u), orbit(u))


def check_type(t, monochrome_four):
    f2 = {pair: q * pair_equal_moment(t, *pair)
          for pair in combinations(ALL, 2)}
    f3 = {triple: q * triple_equal_moment(t, triple)
          for triple in combinations(ALL, 3)}
    f4 = q * F(monochrome_four, orbit(t))

    if f4 < 0 or any(value < f4 for value in f3.values()):
        return False, ("nested moments", f2, f3, f4)

    # z_m = probability that both pairs in matching m are equal.
    matchings = []
    for a, b in combinations(ALL, 2):
        rest = tuple(x for x in ALL if x not in (a, b))
        pairs = frozenset((frozenset((a, b)), frozenset(rest)))
        if pairs not in matchings:
            matchings.append(pairs)

    upper = []
    for matching in matchings:
        bound = None
        for pair_set in matching:
            pair = tuple(sorted(pair_set))
            i, j = pair
            terms = [f3[tuple(sorted((i, j, x)))]
                     for x in ALL if x not in pair_set]
            candidate = f2[pair] - sum(terms) + 2 * f4
            bound = candidate if bound is None else min(bound, candidate)
        if bound < f4:
            return False, ("negative 2+2/2+1+1 mass", matching, bound, f4)
        upper.append(bound)

    total_lower = (sum(f2.values()) - 2 * sum(f3.values()) + 6 * f4 - 1)
    target = max(3 * f4, total_lower)
    if sum(upper) < target:
        return False, ("negative all-distinct mass", upper, total_lower)

    # Construct exact masses for the 15 equality partitions. z_m is the
    # probability of the two pair equalities in matching m.
    z_values = [f4] * 3
    remaining = target - sum(z_values)
    for i, bound in enumerate(upper):
        increase = min(remaining, bound - f4)
        z_values[i] += increase
        remaining -= increase
    assert remaining == 0
    z = dict(zip(matchings, z_values))
    masses = {}
    masses[(frozenset(ALL),)] = f4
    for singleton in ALL:
        triple = tuple(x for x in ALL if x != singleton)
        masses[(frozenset(triple), frozenset((singleton,)))] = f3[triple] - f4
    for matching in matchings:
        masses[tuple(sorted(matching, key=lambda x: tuple(sorted(x))))] = z[matching] - f4
    for pair in combinations(ALL, 2):
        pair_set = frozenset(pair)
        matching = next(m for m in matchings if pair_set in m)
        other = tuple(x for x in ALL if x not in pair_set)
        p = f2[pair] - f3[tuple(sorted((*pair, other[0])))] \
            - f3[tuple(sorted((*pair, other[1])))] + 2 * f4 - z[matching]
        masses[(pair_set, frozenset((other[0],)), frozenset((other[1],)))] = p
    masses[(frozenset((0,)), frozenset((1,)),
            frozenset((2,)), frozenset((3,)))] = 1 - sum(masses.values())
    assert len(masses) == 15 and min(masses.values()) >= 0
    assert sum(masses.values()) == 1
    for subset, expected in [*f2.items(), *f3.items(), (ALL, f4)]:
        actual = sum(mass for partition, mass in masses.items()
                     if any(set(subset) <= set(block) for block in partition))
        assert actual == expected, (t, subset, actual, expected)
    return True, None


def repeated_or_adjacent_four_count(t):
    distances = {
        (i, j): sum(count for mask, count in enumerate(t)
                    if (mask >> i) & 1 and not ((mask >> j) & 1))
        for i, j in combinations(ALL, 2)
    }
    folded = {pair: min(d, K - d) for pair, d in distances.items()}
    minimum = min(folded.values())
    if minimum == 1:
        return 0
    assert minimum == 0
    pair, d = next((pair, distances[pair]) for pair in distances
                   if distances[pair] in (0, K))
    bit = 1 << pair[0]
    triple = tuple(t[mask] + t[mask | bit]
                   for mask in range(1 << 4) if not mask & bit)
    assert len(triple) == 8
    return Q.triple(triple)


def main():
    triples = Q.setup(K)
    passed = 0
    for index, (_, _, raw) in meta.items():
        t = tuple(raw)
        ok, reason = check_type(t, v[index])
        if not ok:
            print("INFEASIBLE", index, t, reason, flush=True)
            return 1
        passed += 1
        if passed % 10000 == 0:
            print("checked", passed, flush=True)
    degenerate = 0
    for tri in triples:
        for x in Q.choices(tri, K):
            t = tuple(a - b for a, b in zip(tri, x)) + x
            distances = [sum(count for mask, count in enumerate(t)
                             if (mask >> i) & 1 and not ((mask >> j) & 1))
                         for i, j in combinations(ALL, 2)]
            if min(min(d, K - d) for d in distances) >= 2:
                continue
            degenerate += 1
            ok, reason = check_type(t, repeated_or_adjacent_four_count(t))
            if not ok:
                print("INFEASIBLE degenerate", t, reason, flush=True)
                return 1
    print(f"FEASIBLE {passed} distinct nondegenerate orbit types and "
          f"{degenerate} repeated/adjacent representatives; local laws only")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
