"""Exact separator over all cycle types of relative permutations of seven groups.

Each star keeps the exact one-star partition-shape law. The right partition
is obtained by a permutation from one conjugacy class of S7, followed by a
within-group bit-flip mask from one Hamming-weight orbit. Four ordinary-class
matching rules are tested. Exact Fraction columns and an optional rational
Farkas separator are produced.
"""

from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import permutations
from math import comb

import moment_two_stars_symmetric_lp as base


SEPARATOR = tuple(map(F, (
    -1, -1, 1, 0, 0, 0, -1, -1, -1, -1, 1, 1, 0, 1,
    -1, -1, 0, -1, 1, 1, -1, -1, 1, 1, -1, -1, 1, 1,
)))


def cycle_type(p):
    seen, lengths = set(), []
    for i in range(len(p)):
        if i in seen:
            continue
        j, length = i, 0
        while j not in seen:
            seen.add(j)
            length += 1
            j = p[j]
        lengths.append(length)
    return tuple(sorted(lengths, reverse=True))


def group_classes():
    result = defaultdict(list)
    for p in permutations(range(7)):
        result[cycle_type(p)].append(p)
    assert len(result) == 15 and sum(map(len, result.values())) == 5040
    return result


def flip_patterns(source_groups, h):
    """Probabilities of flips on <=2 source groups in a weight-h mask."""
    groups = tuple(dict.fromkeys(source_groups))
    denominator = comb(7, h)
    for bits in __import__("itertools").product((0, 1), repeat=len(groups)):
        ones = sum(bits)
        remaining = h - ones
        if 0 <= remaining <= 7 - len(groups):
            probability = F(comb(7 - len(groups), remaining), denominator)
            yield dict(zip(groups, bits)), probability


def class_image_law(perms, source_groups):
    groups = tuple(dict.fromkeys(source_groups))
    counts = Counter(tuple(p[g] for g in groups) for p in perms)
    denominator = len(perms)
    return [(dict(zip(groups, images)), F(count, denominator))
            for images, count in counts.items()]


def transformed_moment(row, scheme, h, perms):
    left, right, _ = row
    source_groups = tuple((j - 1) // 2 for j in right if j != 0)
    image_law = class_image_law(perms, source_groups)
    total = F(0)
    for image_map, p_image in image_law:
        for bit_map, p_bits in flip_patterns(source_groups, h):
            right2 = []
            for j in right:
                if j == 0:
                    right2.append(0)
                    continue
                group, bit = divmod(j - 1, 2)
                new_group = image_map[group]
                new_bit = bit ^ bit_map[group]
                right2.append(1 + 2 * new_group + new_bit)
            relabel, nxt, normalized = {}, 1, []
            for index in left + tuple(right2):
                if index == 0:
                    normalized.append(0)
                else:
                    if index not in relabel:
                        relabel[index] = nxt
                        nxt += 1
                    normalized.append(relabel[index])
            value = base._moment(tuple(normalized[:len(left)]),
                                 tuple(normalized[len(left):]), scheme)
            total += p_image * p_bits * value
    return total


def main():
    rows = base.build_rows()
    classes = group_classes()
    columns, labels = [], []
    for scheme in range(4):
        for ctype, perms in sorted(classes.items()):
            for h in range(8):
                labels.append((scheme, ctype, h))
                columns.append([transformed_moment(row, scheme, h, perms)
                                for row in rows])
    target = [r[2] for r in rows]
    assert len(columns) == 480 and len(rows) == len(SEPARATOR) == 28
    margins = [sum((SEPARATOR[i] * (columns[j][i] - target[i])
                    for i in range(28)), F(0)) for j in range(len(columns))]
    assert min(margins) == F(59, 17745)
    print("cycle-class columns checked", len(columns), "moment equations", len(rows))
    print("EXACT FARKAS SEPARATOR; minimum margin", min(margins))
    print("dual vector", SEPARATOR)


if __name__ == "__main__":
    main()
