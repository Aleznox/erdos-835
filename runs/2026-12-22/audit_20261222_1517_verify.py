"""Independent re-verification of the seven-block certificates.

Reads audit_20261222_1517_seven.jsonl, re-derives each case's equations
from the definitions (enumerator's local_law/membership_type, rows built
by direct restriction), and checks every stored exact certificate:
non-negative, sums to 1, and matches all 525 local masses exactly.
Also checks index completeness and that stored four_edges/family match
the re-enumerated configuration order.
"""
import json
import os
import sys
from fractions import Fraction as F
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
LANE_B = os.path.join(HERE, "laneB_integral")
os.chdir(LANE_B)
sys.path.insert(0, LANE_B)
import moment_five_block_consistency as M

M.Q.setup(16)
COLUMNS = list(M.set_partitions(range(7)))
FACES = list(combinations(range(7), 4))
# Column indices by (face, restricted partition), built directly.
ROWS = []
for face in FACES:
    rows = {}
    for j, partition in enumerate(COLUMNS):
        rows.setdefault(M.restrict_partition(partition, face), []).append(j)
    ROWS.append(rows)

base = sum(1 << point for point in range(16))
centres = [base] + [base ^ (1 << a) ^ (1 << b)
                    for a in range(16) for b in range(16, 32)]
cases = []
for family, four_edges, blocks in M.seven_block_configurations(base):
    contained = any(
        all(sum((c >> p & 1) != (block >> p & 1) for p in range(32)) // 2 <= 1
            for block in blocks)
        for c in centres)
    if not contained:
        cases.append((family, [list(e) for e in four_edges], blocks))
assert len(cases) == 662

records = {}
with open(os.path.join(HERE, "audit_20261222_1517_seven.jsonl")) as fh:
    for line in fh:
        if line.strip():
            record = json.loads(line)
            assert record["index"] not in records, "duplicate index"
            records[record["index"]] = record
assert sorted(records) == list(range(662)), "indices incomplete"

statuses = {}
supports = []
max_denominator = 0
for index, (family, four_edges, blocks) in enumerate(cases):
    record = records[index]
    assert record["family"] == family
    assert record["four_edges"] == four_edges
    statuses[record["status"]] = statuses.get(record["status"], 0) + 1
    assert record["status"] == "FEASIBLE_EXACT", (index, record["status"])
    candidate = [F(0)] * len(COLUMNS)
    for j, value in record["certificate"]:
        candidate[j] = F(value)
    assert sum(x > 0 for x in candidate) == record["support"]
    assert all(x >= 0 for x in candidate)
    assert sum(candidate) == 1
    for face, rows in zip(FACES, ROWS):
        law = M.local_law(M.membership_type([blocks[i] for i in face]))
        assert len(law) == 15
        for face_partition, target in law.items():
            actual = sum(candidate[j] for j in rows[face_partition])
            assert actual == target, (index, face, face_partition)
    supports.append(record["support"])
    max_denominator = max(max_denominator, record["max_denominator"])

summary = {
    "cases": len(cases),
    "statuses": statuses,
    "support_range": [min(supports), max(supports)],
    "max_denominator": max_denominator,
    "families": {str(f): sum(1 for c in cases if c[0] == f)
                 for f in (1, 2, 3)},
    "certificates_reverified_exactly": len(cases),
}
with open(os.path.join(HERE, "audit_20261222_1517.json"), "w") as fh:
    json.dump(summary, fh, indent=2)
print(json.dumps(summary, indent=2))
print("all certificates reverified exactly")
