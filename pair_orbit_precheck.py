"""Exhaustive per-orbit availability check for pairs of order-17 starters.

This is a necessary-condition audit only. It checks every distinct pair among
the 3,857 starters and each of the 40 translation orbits of triples. It does
not choose representatives or certify a complete pair table.
"""
import numpy as np
from itertools import combinations

from pairs import O, T, edges
from starters import starters


S = starters(17)
M_edges = list(combinations(range(1, 17), 2))
ORBITS = sorted(set(O.values()))
ORBIT_TRIPLES = [[t for t in T if O[t] == orbit] for orbit in ORBITS]
assert len(S) == 3857
assert len(ORBIT_TRIPLES) == 40
assert all(len(ts) == 17 for ts in ORBIT_TRIPLES)

# Each integer is a 17-bit mask of the representatives in one orbit that
# avoid the selected starter matching.
available = np.empty((len(S), len(ORBIT_TRIPLES)), dtype=np.uint32)
for i, matching in enumerate(S):
    matching_edges = set(matching)
    for q, triples in enumerate(ORBIT_TRIPLES):
        mask = 0
        for bit, triple in enumerate(triples):
            if all(edge not in matching_edges for edge in edges[triple]):
                mask |= 1 << bit
        available[i, q] = mask

minimum = np.full((len(S), len(S)), 255, dtype=np.uint8)
maximum = np.zeros((len(S), len(S)), dtype=np.uint8)
total = np.zeros((len(S), len(S)), dtype=np.uint16)
for q in range(len(ORBIT_TRIPLES)):
    common = np.bitwise_and(available[:, q, None], available[None, :, q])
    counts = np.unpackbits(
        common.view(np.uint8).reshape(len(S), len(S), 4), axis=-1
    ).sum(axis=-1)
    minimum = np.minimum(minimum, counts)
    maximum = np.maximum(maximum, counts)
    total += counts.astype(np.uint16)

upper = np.triu_indices(len(S), 1)
min_counts = minimum[upper]
totals = total[upper]
matching_masks = np.zeros((len(S), 2), dtype=np.uint64)
edge_index = {edge: q for q, edge in enumerate(M_edges)}
for i, matching in enumerate(S):
    for edge in matching:
        q = edge_index[edge]
        matching_masks[i, q // 64] |= np.uint64(1) << np.uint64(q % 64)
disjoint = ((matching_masks[:, 0, None] & matching_masks[None, :, 0]) == 0) & (
    (matching_masks[:, 1, None] & matching_masks[None, :, 1]) == 0
)
disjoint_pairs = disjoint[upper]
disjoint_min_counts = min_counts[disjoint_pairs]
disjoint_max_counts = maximum[upper][disjoint_pairs]
disjoint_totals = totals[disjoint_pairs]
assert len(min_counts) == 7_436_296
assert int(min_counts.min()) == 11
assert int(min_counts.max()) == 12
assert int((min_counts == 11).sum()) == 7_430_472
assert int((min_counts == 12).sum()) == 5_824
assert int(totals.min()) == 456
assert int(np.median(totals)) == 456
assert int(totals.max()) == 521
assert set(map(int, np.unique(disjoint_totals))) == {456}
assert set(map(int, np.unique(disjoint_min_counts))) == {11}
max_orbit_histogram = {
    int(v): int(n) for v, n in zip(*np.unique(disjoint_max_counts, return_counts=True))
}
assert max_orbit_histogram == {12: 806_184, 13: 3_540_200, 14: 111_024}

print("distinct_starter_pairs=7436296")
print("minimum_per_orbit_options_histogram={11: 7430472, 12: 5824}")
print("total_allowed_representatives_min_median_max=456 456 521")
print(f"edge_disjoint_starter_pairs={len(disjoint_min_counts)}")
print("edge_disjoint_pair_total_allowed_representatives=456")
print(f"edge_disjoint_pair_max_orbit_options_histogram={max_orbit_histogram}")
print("orbit_availability_obstructions=0")

