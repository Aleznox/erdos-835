"""Exact triple-moment audit for the exchangeable two-star pair coupling."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb, factorial, prod

import moment_two_stars as geometry
import moment_two_stars_coupling as pair_coupling
import three


K = 16
N_BLOCKS = comb(2 * K, K)
def falling(n, r):
    return prod(n - i for i in range(r))


def triple_mono_probability(blocks):
    """The forced all-equal probability from the exact three-block table."""
    cells = [0] * 8
    for point in range(2 * K):
        mask = sum((point in blocks[slot]) << slot for slot in range(3))
        cells[mask] += 1
    assert all(
        sum(cells[mask] for mask in range(8) if mask & bit) == K
        for bit in (1, 2, 4)
    )

    determinant = three.det()
    polynomial = {(0,) * 8: 1}
    for _ in range(K // 2):
        next_polynomial = defaultdict(int)
        for exponent, coefficient in polynomial.items():
            for monomial, factor in determinant.items():
                new_exponent = tuple(a + b for a, b in zip(exponent, monomial))
                next_polynomial[new_exponent] += coefficient * factor
        polynomial = next_polynomial

    orbit_size = factorial(2 * K) // prod(factorial(value) for value in cells)
    harmonic = F(polynomial.get(tuple(cells), 0) * N_BLOCKS, orbit_size)
    pair_kernels = []
    for left, right in ((1, 2), (1, 4), (2, 4)):
        distance = sum(
            cells[mask]
            for mask in range(8)
            if mask & left and not mask & right
        )
        pair_kernels.append(F((-1) ** distance, comb(K, distance)))
    return (1 + K * sum(pair_kernels) + K * (K - 1) * harmonic) / (K + 1) ** 2


def canonical_indices(indices):
    """Orbit representative under permuting and flipping the seven pairs."""
    groups = {}
    flips = {}
    result = []
    for index in indices:
        if index == 0:
            result.append((0, 0))
            continue
        group, bit = divmod(index - 1, 2)
        if group not in groups:
            groups[group] = len(groups)
            flips[group] = bit
        result.append((groups[group] + 1, bit ^ flips[group]))
    return tuple(result)


def triple_orbit_tables(left, right):
    """All G-orbits for cross pairs and 2+1 triples."""
    cross_pairs = {}
    for i in range(15):
        for j in range(15):
            key = canonical_indices((i, j))
            cross_pairs.setdefault(key, [i, j, 0])[2] += 1

    two_left = {}
    for i in range(15):
        for j in range(i + 1, 15):
            for l in range(15):
                representative = (i, j, l)
                key = min(canonical_indices(representative),
                          canonical_indices((j, i, l)))
                two_left.setdefault(key, [representative, 0])[1] += 1

    two_right = {}
    for i in range(15):
        for j in range(15):
            for l in range(j + 1, 15):
                representative = (i, j, l)
                key = min(canonical_indices(representative),
                          canonical_indices((i, l, j)))
                two_right.setdefault(key, [representative, 0])[1] += 1

    def values(orbits, orientation):
        result = []
        for key, (representative, multiplicity) in sorted(orbits.items()):
            i, j, l = representative
            blocks = ((left[i], left[j], right[l]) if orientation == 0
                      else (left[i], right[j], right[l]))
            result.append((key, multiplicity, triple_mono_probability(blocks)))
        return result

    assert len(cross_pairs) == 6
    assert sum(value[2] for value in cross_pairs.values()) == 225
    assert len(two_left) == len(two_right) == 11
    assert sum(value[1] for value in two_left.values()) == 1575
    assert sum(value[1] for value in two_right.values()) == 1575
    pair_values = []
    for key, (i, j, multiplicity) in sorted(cross_pairs.items()):
        distance = geometry.distance(left[i], right[j])
        pair_values.append((key, multiplicity,
                            geometry.pair_equal_probability(distance)))
    assert sum((multiplicity * target for _, multiplicity, target in pair_values),
               F(0)) == F(196, 15)
    return pair_values, values(two_left, 0), values(two_right, 1)


def coupling_triple_probability(aligned):
    """All-equal probability for two left leaves and one right leaf.

    For aligned=True the right leaf has the same index as one left leaf, so
    both use one position of the shared random partition. Otherwise the
    right leaf is a distinct position.
    """
    alpha = F(66647040, 1708679213)
    beta = F(94197488, 1708679213)
    gamma = 1 - alpha - beta
    full_weight = F(664734848470375, 687934197047439)
    a1 = a2 = b_min = b_full = F(0)
    denominator = falling(K, 4 if aligned else 5)

    for shape, shape_weight in pair_coupling.SHAPES.items():
        n = len(shape)
        ordinary_count = n - 1
        sums = [0, F(0), 0, 0]
        assignments = (
            ((special, left_class, left_class, exceptional)
             for special, left_class, exceptional in product(range(n), repeat=3))
            if aligned
            else product(range(n), repeat=4)
        )
        for special, left_class, right_class, exceptional in assignments:
            if left_class == special or right_class == special:
                continue
            positions = (
                (special, left_class, left_class, exceptional)
                if aligned
                else (special, left_class, left_class, right_class, exceptional)
            )
            counts = Counter(positions)
            probability_numerator = 1
            for part, count in counts.items():
                probability_numerator *= falling(shape[part], count)
            if not probability_numerator:
                continue

            if left_class == right_class and exceptional != left_class:
                sums[0] += probability_numerator
            if exceptional == special:
                if right_class == left_class:
                    sums[1] += F(probability_numerator, denominator)
            else:
                if right_class == left_class and left_class != exceptional:
                    sums[1] += F(
                        probability_numerator * (ordinary_count - 2),
                        denominator * (ordinary_count - 1),
                    )
                if not aligned and left_class == exceptional and right_class != exceptional:
                    sums[1] += F(
                        probability_numerator,
                        denominator * (ordinary_count - 1),
                    )
                if not aligned and right_class == exceptional and left_class != exceptional:
                    sums[1] += F(
                        probability_numerator,
                        denominator * (ordinary_count - 1),
                    )
            if not aligned and left_class != right_class:
                h = max(0, 2 * ordinary_count - 15)
                sums[2] += probability_numerator * h
                sums[3] += probability_numerator

        a1 += shape_weight * F(sums[0], denominator)
        a2 += shape_weight * sums[1]
        if ordinary_count >= 2:
            b_min += shape_weight * F(
                sums[2], denominator * ordinary_count * (ordinary_count - 1)
            )
            b_full += shape_weight * F(sums[3], denominator * 14)

    b = (1 - full_weight) * b_min + full_weight * b_full
    return alpha * a1 + beta * a2 + gamma * b, (a1, a2, b)


def main():
    points = set(range(15))
    center_a, center_b = 15, 16
    outside = tuple(range(17, 32))
    permutation = geometry.permutation_with_fixed_points(1)
    left = [points - {i} | {center_a, outside[i]} for i in range(15)]
    right = [
        points - {i} | {center_b, outside[permutation[i]]}
        for i in range(15)
    ]

    required_same_group = triple_mono_probability((left[1], left[2], right[1]))
    required_separate_groups = triple_mono_probability((left[1], left[2], right[3]))
    same_group_vector = [
        triple_mono_probability((left[1], left[2], right[index]))
        for index in range(15)
    ]
    separate_groups_vector = [
        triple_mono_probability((left[1], left[3], right[index]))
        for index in range(15)
    ]
    aligned, aligned_components = coupling_triple_probability(aligned=True)
    separate, separate_components = coupling_triple_probability(aligned=False)
    pair_orbits, two_left_orbits, two_right_orbits = triple_orbit_tables(left, right)
    assert required_same_group == F(1, 210)
    assert required_separate_groups == F(22, 5915)
    assert required_same_group != required_separate_groups
    assert aligned != required_same_group
    assert separate != required_separate_groups
    assert sum(same_group_vector, F(0)) == F(79, 1365)
    assert sum(separate_groups_vector, F(0)) == F(346, 5915)
    assert len(pair_orbits) == 6
    assert len(two_left_orbits) == len(two_right_orbits) == 11

    print("pair-coupling aligned triple prediction", aligned)
    print("aligned A1/A2/B components", *aligned_components)
    print("pair-coupling separate triple prediction", separate)
    print("separate A1/A2/B components", *separate_components)
    print("required all-equal, all pair distances 2", required_same_group)
    print("required all-equal, pair distances 2,3,3", required_separate_groups)
    print("same-group left pair: triple targets over right leaves", same_group_vector)
    print("sum for same-group left pair", sum(same_group_vector, F(0)))
    print("different-group left pair: triple targets over right leaves", separate_groups_vector)
    print("sum for different-group left pair", sum(separate_groups_vector, F(0)))
    print("cross-pair orbit equations (key, multiplicity, target)")
    for row in pair_orbits:
        print(row)
    print("2-left/1-right orbit equations (key, multiplicity, target)")
    for row in two_left_orbits:
        print(row)
    print("1-left/2-right orbit equations (key, multiplicity, target)")
    for row in two_right_orbits:
        print(row)
    print("The exchangeable pair coupling does not extend to the three-block tables.")


if __name__ == "__main__":
    main()
