"""Exact obstruction for arbitrary matching on two-star partition orbits.

Both stars use the same partition shape; the right partition is obtained by
swapping the two positions in every one of the seven geometric pairs. The
partition law is the exact exchangeable shape law. For each orbit of a
partition under permutations/flips of the seven pairs, choose an independent
fractional partial matching of ordinary classes. Bipartite matching
integrality makes each feasible matrix a mixture of actual matchings.
"""

from collections import Counter
from functools import lru_cache
from fractions import Fraction as F
from math import factorial
import sys

import numpy as np
import moment_two_stars as geometry
import moment_two_stars_coupling as coupling
import moment_two_stars_partition_orbits as partition_orbits
import moment_two_stars_symmetric_lp as base


SEPARATOR = tuple(map(F, (
    -1, 0, 0, 0, 0, 0, -1, 0, 1, 0, 0, 0, 0, 0,
    0, 0, 0, -1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0,
)))

KNOWN_SUPPORTS = {
    0x00: (F(0), F(2168403, 26811785)),
    0x01: (F(0), F(5168458, 241306065)),
    0x02: (F(0), F(35923, 487487)),
    0x03: (F(0), F(19868, 1462461)),
    0x04: (F(0), F(19475891, 241306065)),
    0x05: (F(0), F(569858, 26811785)),
    0x06: (F(0), F(1145723, 16087071)),
    0x07: (F(0), F(0)),
    0x0F: (F(0), F(0)),
    0x1F: (F(0), F(0)),
    0x3F: (F(0), F(0)),
    0x7F: (F(0), F(0)),
    0x15: (F(0), F(569858, 26811785)),
}


def shape_count(shape):
    count = factorial(16)
    multiplicities = Counter(shape)
    for size, mult in multiplicities.items():
        count //= factorial(size) ** mult * factorial(mult)
    return count


def class_map(anchors, edges):
    exceptional = next(i for i, flag in enumerate(anchors) if flag & 1)
    special = next(i for i, flag in enumerate(anchors) if flag & 2)
    positions = [None] * 15
    positions[0] = exceptional
    for group, (left_vertex, right_vertex) in enumerate(edges):
        positions[1 + 2 * group] = left_vertex
        positions[2 + 2 * group] = right_vertex
    assert all(value is not None for value in positions)
    return positions, exceptional, special


@lru_cache(maxsize=None)
def local_actions(indices):
    """Uniform images under the 7-pair wreath group for <=3 positions."""
    groups = tuple(dict.fromkeys((i - 1) // 2 for i in indices if i != 0))
    q = len(groups)
    assignments = []
    for source_groups in __import__("itertools").permutations(range(7), q):
        src = dict(zip(groups, source_groups))
        for flips in range(1 << q):
            flip_map = {source_groups[t]: (flips >> t) & 1 for t in range(q)}
            mapped = []
            for index in indices:
                if index == 0:
                    mapped.append(0)
                else:
                    target_group, bit = divmod(index - 1, 2)
                    source_group = src[target_group]
                    mapped.append(1 + 2 * source_group
                                  + (bit ^ flip_map[source_group]))
            assignments.append(tuple(mapped))
    total = len(assignments)
    return [(mapped, F(1, total)) for mapped in assignments]


def sigma_index(index, mask):
    if index == 0:
        return 0
    group, bit = divmod(index - 1, 2)
    if (mask >> group) & 1:
        bit ^= 1
    return 1 + 2 * group + bit


def orbit_row_coefficients(row, positions, special, allowed_edges,
                           sigma_mask=0x7F):
    left, right, _ = row
    combined = left + right
    coefficients = Counter()
    for mapped, probability in local_actions(combined):
        left_classes = [positions[i] for i in mapped[:len(left)]]
        right_classes = [positions[sigma_index(i, sigma_mask)]
                         for i in mapped[len(left):]]
        if len(set(left_classes)) != 1 or len(set(right_classes)) != 1:
            continue
        u, v = left_classes[0], right_classes[0]
        if u == special or v == special or (u, v) not in allowed_edges:
            continue
        coefficients[(u, v)] += probability
    return coefficients


def max_matching_value(allowed, edge_cost, h_min, negate=False):
    rows = sorted({u for u, _ in allowed})
    columns = sorted({v for _, v in allowed})
    column_bit = {v: i for i, v in enumerate(columns)}
    costs = {edge: (-cost if negate else cost)
             for edge, cost in edge_cost.items()}
    dp = {0: F(0)}
    allowed_set = set(allowed)
    for u in rows:
        next_dp = dict(dp)  # leave this class unmatched
        for mask, value in dp.items():
            for v in columns:
                bit = 1 << column_bit[v]
                edge = (u, v)
                if mask & bit or edge not in allowed_set:
                    continue
                new_mask = mask | bit
                candidate = value + costs.get(edge, F(0))
                if candidate > next_dp.get(new_mask, F(-10**100)):
                    next_dp[new_mask] = candidate
        dp = next_dp
    best = max(value for mask, value in dp.items()
               if mask.bit_count() >= h_min)
    return -best if negate else best


def main(sigma_mask=0x7F):
    rows = base.build_rows()
    orbit_records = []
    for shape in coupling.SHAPES:
        reps = partition_orbits.enumerate_shape(shape)
        raw_count = shape_count(shape)
        for anchors, edges in reps.values():
            size = partition_orbits.orbit_size(anchors, edges)
            orbit_weight = coupling.SHAPES[shape] * F(size, raw_count)
            orbit_records.append((shape, anchors, edges, orbit_weight))
    assert len(orbit_records) == 1592
    assert len(rows) == len(SEPARATOR) == 28
    support_min = support_max = F(0)
    total_orbit_mass = F(0)
    for shape, anchors, edges, orbit_weight in orbit_records:
        positions, exceptional, special = class_map(anchors, edges)
        ordinary = [i for i in range(len(anchors)) if i != special]
        s = len(ordinary)
        h_min = max(0, 2 * s - 15)
        allowed = [(u, v) for u in ordinary for v in ordinary
                   if not (exceptional != special and u == exceptional
                           and v == exceptional)]
        edge_cost = {edge: F(0) for edge in allowed}
        for row_number, row in enumerate(rows):
            coefficients = orbit_row_coefficients(row, positions, special,
                                                   set(allowed), sigma_mask)
            for edge, coefficient in coefficients.items():
                edge_cost[edge] += (SEPARATOR[row_number] * orbit_weight
                                    * coefficient)
        support_max += max_matching_value(allowed, edge_cost, h_min)
        support_min += max_matching_value(allowed, edge_cost, h_min, negate=True)
        total_orbit_mass += orbit_weight
    target_value = sum((SEPARATOR[i] * rows[i][2] for i in range(28)), F(0))
    assert total_orbit_mass == 1
    assert target_value == F(4, 455)
    if sigma_mask in KNOWN_SUPPORTS:
        assert (support_min, support_max) == KNOWN_SUPPORTS[sigma_mask]
    if sigma_mask == 0x7F:
        assert support_min == support_max == 0
    print("partition orbits", len(orbit_records),
          "exact matching support interval", support_min, support_max)
    print("relative flip mask", hex(sigma_mask))
    print("dual target value", target_value)
    print("separates target:", not (support_min <= target_value <= support_max))
    print("dual vector", SEPARATOR)


if __name__ == "__main__":
    main(int(sys.argv[1], 0) if len(sys.argv) > 1 else 0x7F)
