#!/usr/bin/env python3
"""Cost probe after audit_20261222_0157 timed out on alt 0 (375 first-slot
candidates, nodecap 2M each too expensive). Probe: alt sample 0, first
8 candidates (omitted originals first), nodecap 200k, timed singly.
Controls already passed in audit_20261222_0157.out (pos 1, neg 0)."""
import json, subprocess, time
from collections import Counter
from itertools import combinations
from pathlib import Path
HERE = Path(__file__).resolve().parent
t0 = time.time()

def starters(p):
    out = []
    def rec(V, D, M):
        if not V: out.append(set(M)); return
        x = min(V)
        for y in sorted(V - {x}):
            d = min(y - x, p + x - y)
            if d not in D: rec(V - {x, y}, D | {d}, M + ((x, y),))
    rec(set(range(1, p)), set(), ()); return out

S = starters(17); assert len(S) == 3857
TRIPLES = list(combinations(range(17), 3)); EDGES = set(combinations(range(17), 2))
TEDGES = [tuple(combinations(t, 2)) for t in TRIPLES]
def orbit(t): return min(tuple(sorted((x - a) % 17 for x in t)) for a in t)
ORB = [orbit(t) for t in TRIPLES]; ORBITS = sorted(set(ORB)); assert len(ORBITS) == 40
OIDX = {o: i for i, o in enumerate(ORBITS)}
cfgs = json.load(open(HERE / "central_six_configs.json")) + \
       json.load(open(HERE / "central_six_configs_cfg3_new.json"))["configs"]
cfg = cfgs[3]; central, neigh, tables = cfg["central"], cfg["neighbours"], cfg["tables"]
assert central == 1121 and neigh == [2283, 926, 3592, 2877, 3176, 678]

def verify_table(tb, nb, forbidden):
    assert len(tb) == 40 and len(set(tb)) == 40 and not (set(tb) & forbidden)
    tris = [TRIPLES[t] for t in tb]
    assert Counter(e for t in tris for e in combinations(t, 2)) == Counter(EDGES - S[central] - S[nb])
    assert Counter(orbit(t) for t in tris) == Counter(ORBITS)

seen = {}
for h in (0, 1):
    for t in json.load(open(HERE / f"central_bigmove_cfg3_chunk{h}.json"))["results"]:
        for alt in t["alternative_tables"]:
            key = (t["rechoose"], tuple(alt))
            if key not in seen:
                verify_table(list(alt), neigh[t["rechoose"]], set())
                seen[key] = {i: len(set(alt) & set(tables[i])) for i in range(6) if i != t["rechoose"]}
ranked = sorted(seen.items(), key=lambda kv: (-sum(1 for v in kv[1].values() if v == 0),
                                              sum(kv[1].values()), kv[0][0]))
sample = [(k, alt, ov) for (k, alt), ov in ranked
          if sum(1 for v in ov.values() if v == 0) == 2]
k, alt, ov = sample[0]
kept_idx = [k] + [i for i, v in ov.items() if v == 0]
kept_nbs = [neigh[i] for i in kept_idx]
forbidden = set(alt).union(*[set(tables[i]) for i in kept_idx[1:]])
assert len(forbidden) == 120
omitted = [neigh[i] for i, v in ov.items() if v > 0]
ms = [S[central]] + [S[i] for i in kept_nbs]
cands = [i for i, s in enumerate(S) if all(s.isdisjoint(m) for m in ms)]
cands.sort(key=lambda nb: (nb not in omitted, nb))
print("alt0 rechoose", k, "neigh", neigh[k], "overlap", ov,
      "kept", kept_nbs, "candidates", len(cands), "first8", cands[:8], flush=True)

def one(nb, nodecap):
    forb_edges = S[central] | S[nb]
    target = sorted(EDGES - forb_edges); eidx = {e: i for i, e in enumerate(target)}
    rows = []
    for tid in range(len(TRIPLES)):
        if tid in forbidden or any(e in forb_edges for e in TEDGES[tid]): continue
        rows.append((tid, [eidx[e] for e in TEDGES[tid]] + [120 + OIDX[ORB[tid]]]))
    inp = ["1", f"160 {len(rows)} 1 {nodecap}"] + \
          [f"{tid} 4 " + " ".join(map(str, c)) for tid, c in rows]
    ta = time.time()
    p = subprocess.run([str(HERE / "audit_20261222_0157_dlx")], input="\n".join(inp),
                       capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr
    lines = [ln for ln in p.stdout.splitlines() if ln.strip()]
    parts = lines[0].split()
    found, nodes, capped = int(parts[1]), int(parts[2]), int(parts[3])
    sol = None
    if found > 0:
        sol = sorted(map(int, lines[1].split()))
        verify_table(sol, nb, forbidden)
    return {"neighbour": nb, "rows": len(rows), "found": found, "nodes": nodes,
            "capped": bool(capped), "s": round(time.time() - ta, 3), "table": sol}

res = []
for nb in cands[:8]:
    r = one(nb, 200_000)
    res.append(r)
    print(r["neighbour"], "rows", r["rows"], "found", r["found"], "nodes", r["nodes"],
          "capped", r["capped"], "s", r["s"], "elapsed", round(time.time() - t0, 1), flush=True)
out = {"alt_sample_index": 0, "rechoose": k, "neighbour": neigh[k],
       "overlap": {str(i): v for i, v in ov.items()}, "kept_neighbours": kept_nbs,
       "candidates_total": len(cands), "nodecap": 200_000, "probe": res,
       "runtime_s": round(time.time() - t0, 2)}
(HERE / "audit_20261222_0157_probe.json").write_text(json.dumps(out, indent=1))
print("DONE", out["runtime_s"])
