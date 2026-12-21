"""Exhaustive per-orbit availability check for pairs of order-17 starters.

This is a necessary-condition audit only. It checks every distinct pair among
the 3,857 starters and each of the 40 translation orbits of triples. It does
not choose representatives or certify a complete pair table.
"""
import numpy as np

from pairs import O, T, edges
from starters import starters


S = starters(17)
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
total = np.zeros((len(S), len(S)), dtype=np.uint16)
for q in range(len(ORBIT_TRIPLES)):
    common = np.bitwise_and(available[:, q, None], available[None, :, q])
    counts = np.unpackbits(
        common.view(np.uint8).reshape(len(S), len(S), 4), axis=-1
    ).sum(axis=-1)
    minimum = np.minimum(minimum, counts)
    total += counts.astype(np.uint16)

upper = np.triu_indices(len(S), 1)
min_counts = minimum[upper]
totals = total[upper]
assert len(min_counts) == 7_436_296
assert int(min_counts.min()) == 11
assert int(min_counts.max()) == 12
assert int((min_counts == 11).sum()) == 7_430_472
assert int((min_counts == 12).sum()) == 5_824
assert int(totals.min()) == 456
assert int(np.median(totals)) == 456
assert int(totals.max()) == 521

print("distinct_starter_pairs=7436296")
print("minimum_per_orbit_options_histogram={11: 7430472, 12: 5824}")
print("total_allowed_representatives_min_median_max=456 456 521")
print("orbit_availability_obstructions=0")

