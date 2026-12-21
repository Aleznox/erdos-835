"""Count scaling-equivalence classes of edge-disjoint order-17 starters.

With an optional output path argument, also write one representative
``i j size`` per class, sorted by ``(size, i, j)``.  The indices refer to
``starters(17)`` in its deterministic generation order.
"""
import sys
from collections import Counter
from itertools import combinations

from starters import starters


S = starters(17)
EDGES = list(combinations(range(1, 17), 2))
EDGE_ID = {edge: q for q, edge in enumerate(EDGES)}

base_masks = []
scaled_masks = []
for matching in S:
    base = 0
    images = []
    for edge in matching:
        base |= 1 << EDGE_ID[edge]
    for multiplier in range(1, 17):
        image = 0
        for a, b in matching:
            edge = tuple(sorted((multiplier * a % 17, multiplier * b % 17)))
            image |= 1 << EDGE_ID[edge]
        images.append(image)
    base_masks.append(base)
    scaled_masks.append(images)

# Multiplication by h permutes the 40 translation orbits of triples and the
# starter matchings. Therefore existence of a pair table is invariant on each
# orbit of unordered, edge-disjoint matching pairs under this action.
classes = {}
disjoint_pair_count = 0
for i, left in enumerate(base_masks):
    for j in range(i + 1, len(base_masks)):
        if left & base_masks[j]:
            continue
        disjoint_pair_count += 1
        key = min(
            tuple(sorted((scaled_masks[i][h], scaled_masks[j][h])))
            for h in range(16)
        )
        if key not in classes:
            classes[key] = [i, j, 0]
        classes[key][2] += 1

orbit_sizes = Counter(record[2] for record in classes.values())
assert disjoint_pair_count == 4_457_408
assert len(classes) == 278_658
assert orbit_sizes == Counter({16: 278_518, 8: 140})
assert sum(size * count for size, count in orbit_sizes.items()) == disjoint_pair_count

print(f"edge_disjoint_pairs={disjoint_pair_count}")
print(f"multiplier_pair_classes={len(classes)}")
print(f"class_size_histogram={dict(sorted(orbit_sizes.items()))}")

if len(sys.argv) > 2:
    raise SystemExit("usage: starter_pair_orbits.py [representatives.txt]")
if len(sys.argv) == 2:
    representatives = sorted(
        (record[2], record[0], record[1]) for record in classes.values()
    )
    with open(sys.argv[1], "w", encoding="ascii") as output:
        for size, i, j in representatives:
            output.write(f"{i} {j} {size}\n")
    print(f"representatives_written={len(representatives)} path={sys.argv[1]}")

