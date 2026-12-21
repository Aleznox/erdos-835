"""Exact 32-column LP for a shared-partition two-star coupling family.

Four class-matching rules are combined with a uniform mask from each of the
eight S7-orbits of within-pair swaps. Each of the 28 pair/triple orbit moments
is computed by exact partition-slot enumeration. HiGHS searches the rational
moment polytope; feasibility is only reported as exact if rational weights
are recovered and all 29 equations recheck with Fraction.
"""

from collections import Counter
from functools import lru_cache
from fractions import Fraction as F
from itertools import product
from math import prod

import moment_two_stars as geometry
import moment_two_stars_coupling as coupling
import moment_two_stars_triples as triples


SEPARATOR = tuple(map(F, (
    -1, -1, F(4852643, 6840331), F(-31, 11984), F(-31, 11984),
    F(-741590, 3527227), -1, -1, -1, 1, 1, 1, 1, 1, -1, -1,
    1, -1, 1, 1, -1, -1, 1, 1, -1, -1, 1, 1,
)))


def falling(n, r):
    return prod(n - i for i in range(r))


def flip(index, mask):
    if index == 0:
        return 0
    group, bit = divmod(index - 1, 2)
    return index if not (mask >> group) & 1 else index + (1 if bit == 0 else -1)


def matching_probability(scheme, shape, special, exceptional, u, v):
    if u == special or v == special:
        return F(0)
    s = len(shape) - 1
    if scheme == 0:  # identity except the exceptional class is unmatched
        return F(u == v and u != exceptional)
    if scheme == 1:  # transpose exceptional with a uniform other ordinary class
        if exceptional == special:
            return F(u == v)
        if u == v and u not in (special, exceptional):
            return F(s - 2, s - 1)
        if u == exceptional and v not in (special, exceptional):
            return F(1, s - 1)
        if v == exceptional and u not in (special, exceptional):
            return F(1, s - 1)
        return F(0)
    if scheme == 2:  # uniform minimum-size partial derangement
        h = max(0, 2 * s - 15)
        return F(h, s * (s - 1)) if s >= 2 and u != v else F(0)
    return F(1, 14) if u != v else F(0)  # random color derangement


def moment(row, scheme, mask):
    left_indices, right_indices, _ = row
    right_indices = tuple(flip(j, mask) for j in right_indices)
    relabel = {}
    next_label = 1
    normalized = []
    for index in left_indices + right_indices:
        if index == 0:
            normalized.append(0)
        else:
            if index not in relabel:
                relabel[index] = next_label
                next_label += 1
            normalized.append(relabel[index])
    left = tuple(normalized[:len(left_indices)])
    right = tuple(normalized[len(left_indices):])
    return _moment(left, right, scheme)


@lru_cache(maxsize=None)
def _moment(left_indices, right_indices, scheme):
    # One physical partition slot is shared by the two stars. Index 0 is the
    # exceptional leaf on both sides, so all appearances of it are identical.
    tags = [("S", -1), ("P", 0)]
    tags += [("P", i) for i in left_indices]
    tags += [("P", j) for j in right_indices]
    unique = list(dict.fromkeys(tags))

    # Union tagged positions required to lie in the same partition class:
    # all selected left leaves share a class and all selected right leaves do.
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
    comp_of = {i: c for c, indices in enumerate(comps) for i in indices}
    sizes = [len(indices) for indices in comps]
    total = F(0)

    for shape, shape_weight in coupling.SHAPES.items():
        n = len(shape)
        denominator = falling(16, len(unique))
        subtotal = F(0)
        for slots in product(range(n), repeat=len(comps)):
            counts = Counter()
            for c, slot in enumerate(slots):
                counts[slot] += sizes[c]
            numerator = prod(falling(shape[slot], count)
                             for slot, count in counts.items())
            if not numerator:
                continue
            assign = {tag: slots[comp_of[i]] for i, tag in enumerate(unique)}
            special = assign[("S", -1)]
            exceptional = assign[("P", 0)]
            u = assign[("P", left_indices[0])] if left_indices else None
            v = assign[("P", right_indices[0])] if right_indices else None
            if u is None or v is None:
                continue
            q = matching_probability(scheme, shape, special, exceptional, u, v)
            subtotal += F(numerator, denominator) * q
        total += shape_weight * subtotal
    return total


def build_rows():
    points = set(range(15))
    outside = tuple(range(17, 32))
    perm = geometry.permutation_with_fixed_points(1)
    left = [points - {i} | {15, outside[i]} for i in range(15)]
    right = [points - {i} | {16, outside[perm[i]]} for i in range(15)]
    pairs, llr, lrr = triples.triple_orbit_tables(left, right)
    rows = []
    pair_reps = {}
    for i in range(15):
        for j in range(15):
            pair_reps.setdefault(triples.canonical_indices((i, j)), (i, j))
    for key, _, target in pairs:
        i, j = pair_reps[key]
        rows.append(((i,), (j,), target))
    for orientation, orbit_list in ((0, llr), (1, lrr)):
        reps = {}
        if orientation == 0:
            for i in range(15):
                for j in range(i + 1, 15):
                    for l in range(15):
                        key = min(triples.canonical_indices((i, j, l)),
                                  triples.canonical_indices((j, i, l)))
                        reps.setdefault(key, (i, j, l))
        else:
            for i in range(15):
                for j in range(15):
                    for l in range(j + 1, 15):
                        key = min(triples.canonical_indices((i, j, l)),
                                  triples.canonical_indices((i, l, j)))
                        reps.setdefault(key, (i, j, l))
        for key, _, target in orbit_list:
            i, j, l = reps[key]
            rows.append(((i, j) if orientation == 0 else (i,),
                         (l,) if orientation == 0 else (j, l), target))
    assert len(rows) == 28
    return rows


def main():
    rows = build_rows()
    masks = [tuple(mask for mask in range(128) if mask.bit_count() == h)
             for h in range(8)]
    columns = []
    labels = []
    for scheme in range(4):
        for h, orbit in enumerate(masks):
            labels.append((scheme, h))
            columns.append([
                sum((moment(row, scheme, mask) for mask in orbit), F(0)) / len(orbit)
                for row in rows
            ])
    target = [row[2] for row in rows]
    assert len(SEPARATOR) == len(target) == 28
    margins = [sum((SEPARATOR[i] * (columns[j][i] - target[i])
                    for i in range(28)), F(0)) for j in range(32)]
    assert min(margins) > 0
    print("exact columns checked", len(columns), "moment equations", len(rows))
    print("EXACT FARKAS SEPARATOR; minimum margin", min(margins))
    print("dual vector", SEPARATOR)
    print("No solution in this shared-partition / four-scheme family.")


if __name__ == "__main__":
    main()
