#!/usr/bin/env python3
"""Fresh own-code unit 2026-12-22 02:17 CET.
Next step from 02:07: enumerate up to 8 tables for candidate neighbour 7
compatible with alt0's 3 fixed tables (2283-alt/3176/678, central 1121),
using a new DLX that returns up to N solutions; control: first table must
equal the one found at 02:07. Then test completion (2 remaining slots,
exhaustive over candidates, cap 5M nodes/candidate, capped = unknown)
for the 2nd and 3rd tables of 7. Every table/config reverified from
definitions. No repo code executed; definitions rebuilt here."""
import json, subprocess, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path
HERE = Path(__file__).resolve().parent
BIN = HERE / "audit_20261222_0217_dlx"
t0 = time.time(); NODECAP = 5_000_000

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

def verify_config(nbs, tbs):
    ms = [S[central]] + [S[i] for i in nbs]
    for a, b in combinations(ms, 2): assert a.isdisjoint(b)
    used = set()
    for nb, tb in zip(nbs, tbs):
        verify_table(tb, nb, used); used.update(tb)
    assert len(used) == 40 * len(nbs)

# reconstruct alt0 (sample 0 of the 102) as at 01:47-02:07
seen = {}
for h in (0, 1):
    for t in json.load(open(HERE / f"central_bigmove_cfg3_chunk{h}.json"))["results"]:
        for alt in t["alternative_tables"]:
            key = (t["rechoose"], tuple(alt))
            if key not in seen:
                seen[key] = {i: len(set(alt) & set(tables[i])) for i in range(6) if i != t["rechoose"]}
assert len(seen) == 107
ranked = sorted(seen.items(), key=lambda kv: (-sum(1 for v in kv[1].values() if v == 0),
                                              sum(kv[1].values()), kv[0][0]))
sample = [(k, alt, ov) for (k, alt), ov in ranked
          if sum(1 for v in ov.values() if v == 0) == 2]
assert len(sample) == 102
k, alt, ov = sample[0]
kept_idx = [k] + [i for i, v in ov.items() if v == 0]
kept_nbs = [neigh[i] for i in kept_idx]
kept_tbs = [list(alt)] + [tables[i] for i in kept_idx[1:]]
forbidden = set(alt).union(*[set(tables[i]) for i in kept_idx[1:]])
assert kept_nbs == [2283, 3176, 678] and len(forbidden) == 120
verify_config(kept_nbs, kept_tbs)
prev = json.load(open(HERE / "audit_20261222_0207.json"))
prev7 = [r for r in prev["probe_cap5M"]["results"] if r["neighbour"] == 7][0]
assert prev7["found"] == 1 and prev7["table"]

def rows_for(nb, forb):
    forb_edges = S[central] | S[nb]
    target = sorted(EDGES - forb_edges); eidx = {e: i for i, e in enumerate(target)}
    return [(tid, [eidx[e] for e in TEDGES[tid]] + [120 + OIDX[ORB[tid]]])
            for tid in range(len(TRIPLES))
            if tid not in forb and not any(e in forb_edges for e in TEDGES[tid])]

def run(tasks, cap=1, nodecap=NODECAP, timeout=600):
    """tasks: list of (nb, forbidden). Returns list of dicts with tables."""
    inp = [str(len(tasks))]
    for nb, forb in tasks:
        rows = rows_for(nb, forb)
        inp.append(f"160 {len(rows)} {cap} {nodecap}")
        inp += [f"{tid} 4 " + " ".join(map(str, c)) for tid, c in rows]
    ta = time.time()
    p = subprocess.run([str(BIN)], input="\n".join(inp),
                       capture_output=True, text=True, timeout=timeout)
    wall = time.time() - ta
    assert p.returncode == 0, p.stderr
    lines = [ln for ln in p.stdout.splitlines() if ln.strip()]
    out, i = [], 0
    for nb, forb in tasks:
        parts = lines[i].split(); i += 1
        found, nodes, capped = int(parts[1]), int(parts[2]), int(parts[3])
        sols = []
        for _ in range(found):
            sol = sorted(map(int, lines[i].split())); i += 1
            verify_table(sol, nb, forb)
            sols.append(sol)
        out.append({"neighbour": nb, "found": found, "nodes": nodes,
                    "capped": bool(capped), "tables": sols})
    assert i == len(lines)
    return out, wall

def run_parallel(tasks, workers=4):
    chunks = [tasks[i::workers] for i in range(workers) if tasks[i::workers]]
    ta = time.time()
    with ThreadPoolExecutor(max_workers=workers) as ex:
        parts = list(ex.map(lambda ch: run(ch)[0], chunks))
    wall = time.time() - ta
    merged = {}
    for part in parts:
        for r in part: merged[r["neighbour"]] = r
    return [merged[nb] for nb, _ in tasks], wall

def candidates(nbs):
    ms = [S[central]] + [S[i] for i in nbs]
    return [i for i, s in enumerate(S) if all(s.isdisjoint(m) for m in ms)]


prevb=json.load(open(HERE/"audit_20261222_0217b.json"))
r166=[r for r in prevb["results"] if r["neighbour"]==166][0]
assert r166["found"]==1
enum,wall=run([(166,forbidden)],cap=8,nodecap=60_000_000)
e=enum[0]
print("enum166 found",e["found"],"nodes",e["nodes"],"capped",e["capped"],"wall",round(wall,2),flush=True)
assert e["tables"][0]==sorted(r166["tables"][0])
print("control OK first table equals 0217b table")
out={"candidate":166,"found":e["found"],"nodes":e["nodes"],"capped":e["capped"],
     "nodecap":60_000_000,"wall_s":round(wall,2),"tables":e["tables"],
     "control_first_equals_0217b":True,"runtime_s":round(time.time()-t0,2)}
(HERE/"audit_20261222_0217c.json").write_text(json.dumps(out,indent=1))
print("DONE",out["runtime_s"])
