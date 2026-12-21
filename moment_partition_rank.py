"""Exact rank of four-slot equality-partition data from monochrome moments."""

from fractions import Fraction
from itertools import combinations


def partitions(items):
    if not items:
        yield ()
        return
    first = items[0]
    for tail in partitions(items[1:]):
        yield ((first,),) + tail
        for i, block in enumerate(tail):
            yield tail[:i] + ((first,) + block,) + tail[i + 1 :]


def rref_rank(matrix):
    a = [[Fraction(x) for x in row] for row in matrix]
    rank = 0
    for col in range(len(a[0])):
        pivot = next((i for i in range(rank, len(a)) if a[i][col]), None)
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        value = a[rank][col]
        a[rank] = [x / value for x in a[rank]]
        for i in range(len(a)):
            if i != rank and a[i][col]:
                value = a[i][col]
                a[i] = [x - value * y for x, y in zip(a[i], a[rank])]
        rank += 1
    return rank


def main():
    labels = tuple(range(4))
    raw = set()
    for p in partitions(labels):
        raw.add(tuple(sorted(tuple(sorted(block)) for block in p)))
    cols = sorted(raw)
    subsets = [s for size in range(2, 5) for s in combinations(labels, size)]
    matrix = [[int(any(set(s) <= set(block) for block in p)) for p in cols]
              for s in subsets]
    matrix.append([1] * len(cols))  # normalization
    rank = rref_rank(matrix)
    print(f"partitions={len(cols)} constraints={len(matrix)} rank={rank} nullity={len(cols)-rank}")
    assert (len(cols), len(matrix), rank) == (15, 12, 12)


if __name__ == "__main__":
    main()
