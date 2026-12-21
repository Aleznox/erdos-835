"""Exact separator for two-star partial class-matching families.

For each partition shape, relative S14 cycle type, and admissible matching
size, test two uniform partial matching laws: all matchings avoiding the
exceptional edge, and all matchings avoiding every diagonal edge. The exact
shape marginal is enforced in the separation certificate.
"""

from collections import Counter
from functools import lru_cache
from fractions import Fraction as F
from itertools import product
from math import comb, factorial, prod

import moment_two_stars_s14_cycle_lp as s14
import moment_two_stars_symmetric_lp as base
import moment_two_stars_coupling as coupling


SEPARATOR = tuple(map(F, (
    -1, F(2856332, 792066581), 1, -1, -1, 1, -1, -1,
    -1, 1, F(39536929, 93196660), -1, 1, 1, -1, -1,
    1, -1, 1, 1, -1, -1, 1, -1, -1, -1, 1, 1,
    -1, F(-803624415, 806957092), F(-208091866, 208998105), -1,
)))


def choose(n, k):
    return comb(n, k) if 0 <= k <= n else 0


def match_count(s, h):
    return choose(s, h) ** 2 * factorial(h) if h >= 0 else 0


def partial_edge_probability(shape, special, exceptional, u, v, h,
                             derange_all=False):
    s = len(shape) - 1
    if s == 0 or u == special or v == special:
        return F(0)
    if derange_all:
        if s < 2 or u == v:
            return F(0)
        return F(h, s * (s - 1))
    if exceptional == special:
        return F(h, s * s)
    if u == exceptional and v == exceptional:
        return F(0)
    total = match_count(s, h) - match_count(s - 1, h - 1)
    if h == 0:
        return F(0)
    if u == exceptional or v == exceptional:
        containing = match_count(s - 1, h - 1)
    else:
        containing = match_count(s - 1, h - 1) - match_count(s - 2, h - 2)
    return F(containing, total)


def validate_matching_law(shape, h, derange_all=False):
    s = len(shape) - 1
    assert 0 <= h <= s and 2 * s - h <= 15
    if s == 0:
        assert h == 0
        return
    if derange_all:
        if s == 1:
            assert h == 0
            return
        assert s >= 2
        cycle_edges = {(i, (i + 1) % s) for i in range(s)}
        assert len(cycle_edges) == s and all(i != j for i, j in cycle_edges)
        p = F(h, s * (s - 1))
        assert s * (s - 1) * p == h
        assert (s - 1) * p == F(h, s) <= 1
        return
    # If the exceptional class is special, every ordinary edge has inclusion
    # probability h/s^2 and every row has expected degree h/s <= 1.
    p = F(h, s * s)
    assert s * p == F(h, s) <= 1
    if s == 1:
        return
    total = match_count(s, h) - match_count(s - 1, h - 1)
    assert total > 0
    p_exception = F(match_count(s - 1, h - 1), total) if h else F(0)
    p_ordinary = F(match_count(s - 1, h - 1) - match_count(s - 2, h - 2),
                   total) if h else F(0)
    assert 2 * (s - 1) * p_exception + (s - 1) ** 2 * p_ordinary == h
    assert (s - 1) * p_exception <= 1
    assert p_exception + (s - 1) * p_ordinary <= 1


@lru_cache(maxsize=None)
def moment_shape(left_indices, right_indices, shape, h, derange_all=False):
    tags = [("S", -1), ("P", 0)]
    tags += [("P", i) for i in left_indices]
    tags += [("P", i) for i in right_indices]
    unique = list(dict.fromkeys(tags))
    parent = list(range(len(unique)))
    where = {tag: i for i, tag in enumerate(unique)}

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(a, b):
        a, b = find(a), find(b)
        if a != b:
            parent[b] = a

    for selected in (left_indices, right_indices):
        ids = [where[("P", i)] for i in selected]
        for i in ids[1:]:
            union(ids[0], i)
    components = {}
    for i in range(len(unique)):
        components.setdefault(find(i), []).append(i)
    comps = list(components.values())
    comp_of = {i: c for c, ids in enumerate(comps) for i in ids}
    sizes = [len(ids) for ids in comps]
    denominator = prod(16 - i for i in range(len(unique)))
    n = len(shape)
    result = F(0)
    for slots in product(range(n), repeat=len(comps)):
        counts = Counter()
        for c, slot in enumerate(slots):
            counts[slot] += sizes[c]
        numerator = prod(prod(shape[slot] - i for i in range(count))
                         for slot, count in counts.items())
        if not numerator:
            continue
        assign = {tag: slots[comp_of[i]] for i, tag in enumerate(unique)}
        special = assign[("S", -1)]
        exceptional = assign[("P", 0)]
        u = assign[("P", left_indices[0])]
        v = assign[("P", right_indices[0])]
        p = partial_edge_probability(shape, special, exceptional, u, v, h,
                                     derange_all)
        result += F(numerator, denominator) * p
    return result


def transformed_moment(row, shape, h, relative_perm, derange_all=False):
    left, right, _ = row
    nonzero = [j for j in right if j != 0]
    law = s14.image_law(relative_perm, len(set(nonzero)))
    total = F(0)
    for images, probability in law:
        image_map = dict(zip(dict.fromkeys(nonzero), images))
        mapped = tuple(0 if j == 0 else image_map[j] + 1 for j in right)
        relabel, nxt, normalized = {}, 1, []
        for index in left + mapped:
            if index == 0:
                normalized.append(0)
            else:
                if index not in relabel:
                    relabel[index] = nxt
                    nxt += 1
                normalized.append(relabel[index])
        total += probability * moment_shape(
            tuple(normalized[:len(left)]), tuple(normalized[len(left):]),
            shape, h, derange_all)
    return total


def main():
    rows = base.build_rows()
    shapes = list(coupling.SHAPES.items())
    options = []
    columns = []
    for shape, shape_weight in shapes:
        s = len(shape) - 1
        h_min = max(0, 2 * s - 15)
        for ctype in s14.partitions(14):
            perm = s14.cycle_perm(ctype)
            for h in range(h_min, s + 1):
                for derange_all in (False, True):
                    validate_matching_law(shape, h, derange_all)
                    options.append((shape, h, ctype, derange_all))
                    columns.append([transformed_moment(
                        row, shape, h, perm, derange_all) for row in rows])
    target = [r[2] for r in rows]
    m, n = len(rows) + len(shapes), len(options)
    target_vector = target + [weight for _, weight in shapes]
    differences = []
    for j, (shape, h, ctype, derange_all) in enumerate(options):
        shape_row = [F(shape == other_shape) for other_shape, _ in shapes]
        vector = columns[j] + shape_row
        differences.append([vector[i] - target_vector[i] for i in range(m)])
    assert n == 5130 and m == len(SEPARATOR) == 32
    margins = [sum((SEPARATOR[i] * d[i] for i in range(m)), F(0))
               for d in differences]
    assert min(margins) == F(
        72654093504910624562534280832539831027299,
        2899469626912516892830273814238477486411300,
    )
    print("shape/cycle/matching columns checked", n, "equations", m)
    print("EXACT FARKAS SEPARATOR; minimum margin", min(margins))
    print("dual vector", SEPARATOR)


if __name__ == "__main__":
    main()
