#!/usr/bin/env python3
"""17:17 run: candidate-coupling filter test. A completion needs 3 new neighbours
pairwise starter-disjoint (a triangle in the candidate compatibility graph).
Count triangles for all 102 alternatives; a zero would discard an alternative
instantly. Also count candidates in no triangle (individually prunable)."""
import json, time
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
src = (HERE / "audit_20261222_1707.py").read_text().split("ctrl, _")[0]
exec(src)  # defines S, CENTRAL, sample, setup, candidates_for, check_*

t0 = time.time()
rows = []
for idx in range(102):
    k, ov, kept, tbs, forb, omit = setup(idx)
    cands = candidates_for(kept)
    adj = {c: set() for c in cands}
    for a, b in combinations(cands, 2):
        if S[a].isdisjoint(S[b]):
            adj[a].add(b); adj[b].add(a)
    tri = 0; in_tri = set()
    for a in cands:
        for b in adj[a]:
            if b > a:
                common = [c for c in adj[a] & adj[b] if c > b]
                tri += len(common)
                if common:
                    in_tri.update([a, b] + common)
    rows.append({"alt": idx, "pool": len(cands), "triangles": tri,
                 "cands_in_triangle": len(in_tri),
                 "cands_prunable": len(cands) - len(in_tri)})
    print(rows[-1], flush=True)

out = {"rows": rows,
       "min_triangles": min(r["triangles"] for r in rows),
       "max_triangles": max(r["triangles"] for r in rows),
       "alts_zero_triangles": [r["alt"] for r in rows if r["triangles"] == 0],
       "max_prunable": max(r["cands_prunable"] for r in rows),
       "closed_0_4": rows[:5], "runtime_s": round(time.time() - t0, 2)}
(HERE / "audit_20261222_1717_tri.json").write_text(json.dumps(out, indent=1))
print("SUMMARY min_tri", out["min_triangles"], "max_tri", out["max_triangles"],
      "zero", out["alts_zero_triangles"], "max_prunable", out["max_prunable"],
      "closed0-4_tri", [r["triangles"] for r in rows[:5]],
      "runtime", out["runtime_s"], "DONE")
