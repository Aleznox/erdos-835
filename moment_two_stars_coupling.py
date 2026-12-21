"""Exact pair-marginal coupling for two adjacent swap stars at k=16."""

from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import prod


K = 16
F2, F3, F4 = F(1, 15), F(1, 210), F(1, 2730)
TARGET_HIGH, TARGET_LOW = F(1, 15), F(2, 35)

SHAPES = {
    (16,): F(1, 37499),
    (1, 2, 2, 2, 2, 2, 2, 3): F(960, 5357),
    (1, 1, 1, 1, 2, 2, 2, 2, 4): F(9934, 16071),
    (1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2): F(22796, 112497),
}


def falling(n, r):
    return prod(n - i for i in range(r))


def a2_stats(shape):
    """H, S, O for the conditional transposition coupling A2.

    Slot order: special leaf, exceptional leaf, i, j. H is the same-index
    coincidence for i; S uses exceptional leaf versus j; O uses distinct
    i,j, both outside the exceptional leaf.
    """
    n = len(shape)
    s = n - 1
    H = S = O = F(0)
    denom = falling(K, 4)
    for special, exceptional, i, j in product(range(n), repeat=4):
        multiplicities = Counter((special, exceptional, i, j))
        probability = F(1, denom)
        for part, count in multiplicities.items():
            probability *= falling(shape[part], count)
        if not probability:
            continue

        if exceptional == special:
            # The exceptional leaf has the other star's center color;
            # all ordinary parts are matched to themselves.
            if i != special:
                H += probability
            if i == j and i != special:
                O += probability
            continue

        # Exceptional class R is swapped with a uniformly chosen other
        # non-special class Q; all remaining classes are fixed.
        if i not in (special, exceptional):
            H += probability * F(s - 2, s - 1)
        if j not in (special, exceptional):
            S += probability * F(1, s - 1)
        if i != special and j != special:
            if i == j and i != exceptional:
                O += probability * F(s - 2, s - 1)
            elif i != j and (
                (i == exceptional and j not in (special, exceptional))
                or (j == exceptional and i not in (special, exceptional))
            ):
                O += probability * F(1, s - 1)
    return H, S, O


def distinct_non_special(shape):
    """Probability two fixed distinct leaves occupy distinct ordinary parts."""
    numerator = sum(
        shape[a] * shape[b] * shape[c]
        for a, b, c in product(range(len(shape)), repeat=3)
        if a != b and a != c and b != c
    )
    return F(numerator, falling(K, 3))


def main():
    assert sum(SHAPES.values()) == 1
    assert tuple(sorted({len(shape) - 1 for shape in SHAPES})) == (0, 7, 8, 14)

    # A1: match every ordinary class to itself except the class of the one
    # exceptional leaf, which is left unmatched.
    H1 = 1 - F2 - (F2 - F3)
    S1 = F(0)
    O1 = F2 - 2 * F3 + F4

    # A2: if the exceptional class is ordinary, transpose it with a uniformly
    # chosen other ordinary class; if it is special, use the identity.
    stats2 = [a2_stats(shape) for shape in SHAPES]
    H2 = sum(weight * stats[0] for weight, stats in
             zip(SHAPES.values(), stats2))
    S2 = sum(weight * stats[1] for weight, stats in
             zip(SHAPES.values(), stats2))
    O2 = sum(weight * stats[2] for weight, stats in
             zip(SHAPES.values(), stats2))

    # B: no class is matched to itself. For a random partial matching with h
    # edges among s ordinary classes, an ordered edge has chance h/(s(s-1)).
    Lmin = F(0)
    for shape, weight in SHAPES.items():
        s = len(shape) - 1
        h = max(0, 2 * s - 15)
        if s >= 2:
            Lmin += weight * distinct_non_special(shape) * F(h, s * (s - 1))
        assert 0 <= h <= s and 2 * s - h <= 15
    Lfull = F(17, 294)  # a derangement of the 15 common color labels

    # The required same-index value is H=8/105; other distinct indices need
    # L=2/35. Solve the three-way mixture A1/A2/B exactly.
    Htarget = F(2, 15) - TARGET_LOW
    ratio = (O1 - S1) / (S2 - O2)
    alpha = Htarget / (H1 + ratio * H2)
    beta = ratio * alpha
    gamma = 1 - alpha - beta
    Lb = (TARGET_LOW - alpha * S1 - beta * S2) / gamma
    assert gamma > 0 and Lmin <= Lb <= Lfull
    beta_full = (Lb - Lmin) / (Lfull - Lmin)
    assert 0 <= beta_full <= 1

    H = alpha * H1 + beta * H2
    S = alpha * S1 + beta * S2 + gamma * Lb
    O = alpha * O1 + beta * O2 + gamma * Lb
    assert (H, S, O) == (Htarget, TARGET_LOW, TARGET_LOW)
    assert Htarget == F(8, 105)
    assert (Htarget + TARGET_LOW) / 2 == TARGET_HIGH

    print("A1", H1, S1, O1)
    print("A2", H2, S2, O2)
    print("B range", Lmin, Lfull)
    print("mixture A1/A2/B", alpha, beta, gamma)
    print("B full-derangement weight", beta_full, "B target", Lb)
    print("aligned/other cross probabilities", H, S, O)
    print("paired 2x2 average", (H + S) / 2, "target", TARGET_HIGH)
    print("exceptional adjacent cross pair", 0)
    print("All 225 cross pair marginals match the required profile.")


if __name__ == "__main__":
    main()
