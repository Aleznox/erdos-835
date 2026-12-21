"""Exact exploration of fully exchangeable relative permutations on 14 leaves.

For each cycle type of S14, the right star is obtained by conjugating a fixed
permutation by a uniform relabeling of the 14 non-exceptional positions. The
exceptional index 0 remains fixed. This preserves the one-star marginal and
allows arbitrary permutations of the seven geometric pairs, but imposes full
S14 exchangeability on the relative permutation. Four class-matching rules
are tested against all 28 pair/triple moments.
"""

from collections import Counter
from functools import lru_cache
from fractions import Fraction as F
from itertools import product
from math import prod

import moment_two_stars_symmetric_lp as base


SEPARATOR = tuple(map(F, (
    -1, -1, F(3419015, 4097316), -1, F(-34033, 9373896), 1,
    -1, -1, -1, 1, 1, -1, 1, 1, -1, -1, 1, -1, 1, 1,
    -1, -1, 1, -1, F(-7049381, 7176546), 1, 1, 1,
)))


def partitions(n, maximum=None):
    if n == 0:
        yield ()
        return
    maximum = min(n, n if maximum is None else maximum)
    for first in range(maximum, 0, -1):
        for rest in partitions(n - first, first):
            yield (first,) + rest


def cycle_perm(cycle_lengths):
    p = list(range(14))
    start = 0
    for length in cycle_lengths:
        cycle = list(range(start, start + length))
        for i, x in enumerate(cycle):
            p[x] = cycle[(i + 1) % length]
        start += length
    assert start == 14
    return tuple(p)


@lru_cache(maxsize=None)
def image_law(perm, arity):
    """Law of images of fixed ordered distinct labels under a random conjugate."""
    n = 14
    if arity == 0:
        return [((), F(1))]
    if arity == 1:
        counts = Counter()
        for preimage in range(n):
            image = perm[preimage]
            if image == preimage:
                counts[0] += 1
            else:
                for target in range(n):
                    if target != 0:
                        counts[target] += F(1, n - 1)
        return [((target,), F(weight, n)) for target, weight in counts.items()]

    assert arity == 2
    counts = Counter()
    total_preimages = n * (n - 1)
    for x in range(n):
        for y in range(n):
            if y == x:
                continue
            px, py = perm[x], perm[y]
            # Condition on tau(x)=0, tau(y)=1; all other labels are assigned
            # uniformly to the remaining target labels 2,...,13.
            fixed = {x: 0, y: 1}
            def value(z):
                return fixed[z] if z in fixed else None
            a, b = value(px), value(py)
            external_positions = []
            if a is None:
                external_positions.append(0)
            if b is None:
                external_positions.append(1)
            remaining_targets = range(2, n)
            if len(external_positions) == 0:
                counts[(a, b)] += F(1, total_preimages)
            elif len(external_positions) == 1:
                pos = external_positions[0]
                for target in remaining_targets:
                    pair = (target, b) if pos == 0 else (a, target)
                    counts[pair] += F(1, total_preimages * (n - 2))
            else:
                for ta in remaining_targets:
                    for tb in remaining_targets:
                        if ta != tb:
                            counts[(ta, tb)] += F(
                                1, total_preimages * (n - 2) * (n - 3))
    assert sum(counts.values(), F(0)) == 1
    return list(counts.items())


def moment_from_law(row, scheme, law):
    left, right, _ = row
    nonzero = [j for j in right if j != 0]
    arity = len(set(nonzero))
    if arity == 0:
        assert not nonzero
    mapping_law = image_law(law, arity)
    total = F(0)
    for images, probability in mapping_law:
        image_map = dict(zip(dict.fromkeys(nonzero), images))
        right2 = [0 if j == 0 else image_map[j] + 1 for j in right]
        relabel, nxt, normalized = {}, 1, []
        for index in left + tuple(right2):
            if index == 0:
                normalized.append(0)
            else:
                if index not in relabel:
                    relabel[index] = nxt
                    nxt += 1
                normalized.append(relabel[index])
        total += probability * base._moment(
            tuple(normalized[:len(left)]), tuple(normalized[len(left):]), scheme)
    return total


def main():
    rows = base.build_rows()
    cycle_types = list(partitions(14))
    assert len(cycle_types) == 135
    columns, labels = [], []
    for scheme in range(4):
        for ctype in cycle_types:
            perm = cycle_perm(ctype)
            labels.append((scheme, ctype))
            columns.append([moment_from_law(row, scheme, perm) for row in rows])
    target = [r[2] for r in rows]
    assert len(columns) == 540 and len(rows) == len(SEPARATOR) == 28
    margins = [sum((SEPARATOR[i] * (columns[j][i] - target[i])
                    for i in range(28)), F(0)) for j in range(len(columns))]
    assert min(margins) > 0
    print("S14-cycle columns checked", len(columns), "equations", len(rows))
    print("EXACT FARKAS SEPARATOR; minimum margin", min(margins))
    print("dual vector", SEPARATOR)


if __name__ == "__main__":
    main()
