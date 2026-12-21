"""Exact obstruction to identical-index shared partitions for two stars."""

from fractions import Fraction as F

from moment_two_stars_triples import triple_mono_probability


def required_triple_moment():
    points = set(range(15))
    center_a, center_b = 15, 16
    outside = tuple(range(17, 32))
    left = [points - {i} | {center_a, outside[i]} for i in range(15)]
    right = [points - {i} | {center_b, outside[(0, 2, 1, 4, 3, 6, 5,
                                                  8, 7, 10, 9, 12, 11,
                                                  14, 13)[i]]}
             for i in range(15)]
    return triple_mono_probability((left[0], left[1], right[1]))


def main():
    required = required_triple_moment()
    assert required == F(2, 455)

    # In the aligned model, both stars use the same partition P of the 16
    # leaves, with the same index labels. If B0 and B1 share a left color,
    # they lie in one ordinary class u or in the special class.
    #
    # In the special class, B0 and B1 have the opposite center color while
    # C1 has the other center color, so the triple cannot be monochromatic.
    # In an ordinary class u, C1 and C0 also lie in class u because the
    # partition is identically aligned. Making B0,B1,C1 one color requires
    # matching u to u across stars. That same match makes B0 and C0 equal,
    # although those two blocks are adjacent and must differ.
    predicted = F(0)
    assert predicted != required
    print("aligned shared-partition prediction", predicted)
    print("required triple probability", required)
    print("identical-index shared partitions are impossible for this pair of stars")
    print("This does not rule out relative within-pair swaps or different partitions.")


if __name__ == "__main__":
    main()
