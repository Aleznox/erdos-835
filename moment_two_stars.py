"""Exact pair-moment bookkeeping for two adjacent 16-leaf stars."""

from fractions import Fraction as F
from math import comb


K = 16


def pair_equal_probability(distance):
    kernel = F((-1) ** distance, comb(K, distance))
    return (1 + K * kernel) / (K + 1)


def permutation_with_fixed_points(fixed):
    if fixed == 0:
        return tuple((i + 1) % 15 for i in range(15))
    if fixed == 1:
        return (0, *(i + 1 if i % 2 else i - 1 for i in range(1, 15)))
    raise ValueError("this check uses zero or one fixed point")


def distance(left, right):
    return min(len(left - right), len(right - left))


def geometry(fixed):
    X = set(range(15))
    a, b = 15, 16
    Z = tuple(range(17, 32))
    permutation = permutation_with_fixed_points(fixed)
    B = [X - {i} | {a, Z[i]} for i in range(15)]
    C = [X - {i} | {b, Z[permutation[i]]} for i in range(15)]
    counts = {1: 0, 2: 0, 3: 0}
    for left in B:
        for right in C:
            d = distance(left, right)
            assert d in counts
            counts[d] += 1
    assert counts == {1: fixed, 2: 30 - 2 * fixed, 3: 195 + fixed}
    target = sum(counts[d] * pair_equal_probability(d) for d in counts)
    return counts, target


def main():
    # Given the two distinct center colors, each noncenter leaf has
    # probability 1/15 of the other center's color and 14/225 of each
    # of the 15 colors shared by the stars.
    independent_pair = 15 * F(14, 225) ** 2
    independent_total = 225 * independent_pair
    assert independent_pair == F(196, 3375)
    for fixed in (0, 1):
        counts, target = geometry(fixed)
        print(f"fixed_points={fixed} distances={counts} target_sum={target}")
        print(f"independent_sum={independent_total} "
              f"difference={target - independent_total}")
    assert geometry(0)[1] - independent_total == F(8, 105)
    assert geometry(1)[1] == independent_total == F(196, 15)
    # With one fixed point and seven transpositions, the distance-two
    # cross-pairs form seven complete 2-by-2 blocks.
    a, b = 15, 16
    X = set(range(15))
    Z = tuple(range(17, 32))
    p = permutation_with_fixed_points(1)
    B = [X - {i} | {a, Z[i]} for i in range(15)]
    C = [X - {i} | {b, Z[p[i]]} for i in range(15)]
    for u in range(1, 15, 2):
        for i in (u, u + 1):
            for j in (u, u + 1):
                assert distance(B[i], C[j]) == 2
    assert distance(B[0], C[0]) == 1
    print("distance-two cross pairs: seven complete 2-by-2 blocks")

    # In a shared-partition coupling, suppose a random leaf permutation has
    # one-point-match probabilities p2 and p3 on the distance-two and
    # distance-three classes. A two-value color coupling would need H for a
    # matched position and L for distinct positions.
    p2, p3 = F(1, 28), F(1, 14)
    target2, target3 = F(1, 15), F(2, 35)
    H = (target2 * (1 - p3) - target3 * (1 - p2)) / (p2 - p3)
    L = (p2 * target3 - p3 * target2) / (p2 - p3)
    assert (H, L) == (F(-4, 21), F(8, 105))
    print(f"shared-partition ansatz requires H={H}, L={L}; H<0")


if __name__ == "__main__":
    main()
