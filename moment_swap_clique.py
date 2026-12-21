"""Exact 17-block extension for a center and its 16 swap neighbors."""

from fractions import Fraction as F
from itertools import combinations
from math import comb, factorial, prod

import quad as Q
from verify4 import meta, v


K = 16
q = K + 1


def orbit(t):
    return factorial(2 * K) // prod(factorial(x) for x in t)


def falling(x, r):
    return prod(x - i for i in range(r))


def swap_clique_type(r):
    """Membership cells for r distinct one-point swaps of a fixed block."""
    t = [0] * (1 << r)
    t[0] = K - r
    t[-1] = K - r
    for i in range(r):
        t[(1 << r) - 1 - (1 << i)] += 1
        t[1 << i] += 1
    return tuple(t)


def canonical_four(t):
    return min((tuple(g(t)) for g in Q.G4), key=lambda x: tuple(reversed(x)))


def monochrome_any_colour_moment(r, four_counts):
    t = swap_clique_type(r)
    if r == 2:
        d = sum(c for m, c in enumerate(t) if m & 1 and not m & 2)
        return F(1 + K * F((-1) ** d, comb(K, d)), q)
    if r == 3:
        return q * F(Q.triple(t), orbit(t))
    if r == 4:
        count = four_counts[canonical_four(t)]
        return q * F(count, orbit(t))
    raise ValueError("only pair, triple, and quadruple moments are prescribed")


def main():
    Q.setup(K)
    four_counts = {tuple(raw): v[i] for i, (_, _, raw) in meta.items()}
    target = {r: F(1, falling(K - 1, r - 1)) for r in (2, 3, 4)}
    for r in (2, 3, 4):
        got = monochrome_any_colour_moment(r, four_counts)
        assert got == target[r], (r, got, target[r])

    # Pick a random set partition shape, then place its blocks uniformly
    # among the 16 labels. The weights below are an exact certificate.
    weights = {
        (16,): F(1, 37499),
        (1, 2, 2, 2, 2, 2, 2, 3): F(960, 5357),
        (1, 1, 1, 1, 2, 2, 2, 2, 4): F(9934, 16071),
        (1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2): F(22796, 112497),
    }
    assert all(sum(shape) == K for shape in weights)
    assert max(map(len, weights)) <= 15
    assert sum(weights.values()) == 1
    for r in (2, 3, 4):
        got = sum(weight * sum(falling(size, r) for size in shape)
                  / falling(K, r) for shape, weight in weights.items())
        assert got == target[r], (r, got, target[r])

    print("moments", *(f"F{r}={target[r]}" for r in (2, 3, 4)))
    print("exact 16-block partition mixture:")
    for shape, weight in weights.items():
        print(shape, weight)
    print("Assign distinct colors to the leaf parts and an unused color to "
          "the center; at least two colors remain unused.")
    print("All pair/triple/quadruple moments extend to the 17-block star.")


if __name__ == "__main__":
    main()
