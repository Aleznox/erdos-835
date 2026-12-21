"""Exact aggregate pair/triple witness for a shared-partition coupling."""

from collections import Counter
from fractions import Fraction as F
from math import comb

import moment_two_stars_coupling as coupling


def profile_mass(shape, special_size, mass, edges):
    """Record one partial class matching by class-size edge counts."""
    return shape, special_size, F(mass), tuple(edges)


PROFILES = [
    profile_mass((16,), 16, F(1, 37499), []),
    profile_mass((1, 2, 2, 2, 2, 2, 2, 3), 1,
                 F(60, 5357), [(2, 2, 1)]),
    profile_mass((1, 2, 2, 2, 2, 2, 2, 3), 2,
                 F(720, 5357), [(2, 1, 1), (2, 2, 4), (3, 3, 1)]),
    profile_mass((1, 2, 2, 2, 2, 2, 2, 3), 3,
                 F(180, 5357), [(1, 1, 1)]),
    profile_mass((1, 1, 1, 1, 2, 2, 2, 2, 4), 1,
                 F(103952, 1687455), [(1, 1, 1)]),
    profile_mass((1, 1, 1, 1, 2, 2, 2, 2, 4), 1,
                 F(313631, 3374910), [(2, 2, 4), (4, 4, 1)]),
    profile_mass((1, 1, 1, 1, 2, 2, 2, 2, 4), 2,
                 F(252052, 1687455), [(1, 1, 1)]),
    profile_mass((1, 1, 1, 1, 2, 2, 2, 2, 4), 2,
                 F(269483, 1687455), [(1, 2, 3), (1, 4, 1), (2, 1, 2)]),
    profile_mass((1, 1, 1, 1, 2, 2, 2, 2, 4), 4,
                 F(4967, 32142), [(1, 1, 1), (1, 2, 1), (2, 1, 1)]),
    profile_mass((1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2), 1,
                 F(5699, 32142), [(1, 1, 12), (1, 2, 1), (2, 1, 1)]),
    profile_mass((1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2), 2,
                 F(5699, 224994), [(1, 1, 13)]),
]


def edge_totals(edges):
    pair_count = sum(left_size * right_size * multiplicity
                     for left_size, right_size, multiplicity in edges)
    triple_count = sum(comb(left_size, 2) * right_size * multiplicity
                       for left_size, right_size, multiplicity in edges)
    matching_size = sum(multiplicity for _, _, multiplicity in edges)
    return pair_count, triple_count, matching_size


def validate_profile(shape, special_size, mass, edges):
    classes = Counter(shape)
    classes[special_size] -= 1
    if not classes[special_size]:
        del classes[special_size]
    ordinary_count = sum(classes.values())
    row_use, column_use = Counter(), Counter()
    for left_size, right_size, multiplicity in edges:
        assert multiplicity > 0
        row_use[left_size] += multiplicity
        column_use[right_size] += multiplicity
    assert all(row_use[size] <= count for size, count in classes.items())
    assert all(column_use[size] <= count for size, count in classes.items())

    _, _, matching_size = edge_totals(edges)
    assert max(0, 2 * ordinary_count - 15) <= matching_size <= ordinary_count
    return sum(classes.values())


def main():
    assert sum(coupling.SHAPES.values()) == 1
    expected_conditions = Counter()
    for shape, weight in coupling.SHAPES.items():
        counts = Counter(shape)
        for size, count in counts.items():
            expected_conditions[(shape, size)] += weight * F(count * size, 16)

    actual_conditions = Counter()
    pair_sum = triple_sum = F(0)
    for shape, special_size, mass, edges in PROFILES:
        actual_conditions[(shape, special_size)] += mass
        validate_profile(shape, special_size, mass, edges)
        pairs, triples, _ = edge_totals(edges)
        pair_sum += mass * pairs
        triple_sum += mass * triples

    assert actual_conditions == expected_conditions
    assert sum(mass for _, _, mass, _ in PROFILES) == 1
    assert pair_sum == F(196, 15)
    assert triple_sum == F(91, 15)
    print("shared-partition aggregate pair coincidences", pair_sum)
    print("shared-partition aggregate 2-left/1-right triple coincidences", triple_sum)
    print("all class-capacity, matching-size and shape-marginal checks passed")
    print("This matches only aggregate sums, not the individual pair/triple orbits.")


if __name__ == "__main__":
    main()
