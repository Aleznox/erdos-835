#!/usr/bin/env python3
"""Extension of 02:07 unit: candidate 7 has a table compatible with
alt0's 3 fixed tables (kept 2283-alt/3176/678). Try to fill the last
2 slots -> possible new central+6 configuration. Second slot: every
starter disjoint from central+kept+7, table search avoiding the 160
fixed triples, DLX cap 5M/candidate (capped = unknown). For each
second-slot table found, third slot likewise avoiding 200 triples.
Any full configuration reverified from definitions."""
import json, subprocess, time
from collections import Counter
from itertools import combinations
from pathlib import Path
HERE = Path(__file__).resolve().parent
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
assert central == 1121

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
    assert len(used) == 240

# reconstruct alt0 + candidate 7 table from audit_20261222_0207.json
seen = {}
for h in (0, 1):
    for t in json.load(open(HERE / f"central_bigmove_cfg3_chunk{h}.json"))["results"]:
        for alt in t["alternative_tables"]:
            key = (t["rechoose"], tuple(alt))
            if key not in seen:
                seen[key] = {i: len(set(alt) & set(tables[i])) for i in range(6) if i != t["rechoose"]}
ranked = sorted(seen.items(), key=lambda kv: (-sum(1 for v in kv[1].values() if v == 0),
                                              sum(kv[1].values()), kv[0][0]))
sample = [(k, alt, ov) for (k, alt), ov in ranked
          if sum(1 for v in ov.values() if v == 0) == 2]
k, alt, ov = sample[0]
kept_idx = [k] + [i for i, v in ov.items() if v == 0]
kept_nbs = [neigh[i] for i in kept_idx]
kept_tbs = [list(alt)] + [tables[i] for i in kept_idx[1:]]
prev = json.load(open(HERE / "audit_20261222_0207.json"))
r7 = [r for r in prev["probe_cap5M"]["results"] if r["neighbour"] == 7][0]
assert r7["found"] == 1 and r7["table"]
base_nbs = kept_nbs + [7]
base_tbs = kept_tbs + [r7["table"]]
verify_config(base_nbs, base_tbs) if len(base_nbs) == 6 else None
used = set()
for nb, tb in zip(base_nbs, base_tbs):
    verify_table(tb, nb, used); used.update(tb)
assert len(used) == 160
print("base neighbours", base_nbs, "fixed triples", len(used), flush=True)

def rows_for(nb, forbidden):
    forb_edges = S[central] | S[nb]
    target = sorted(EDGES - forb_edges); eidx = {e: i for i, e in enumerate(target)}
    return [(tid, [eidx[e] for e in TEDGES[tid]] + [120 + OIDX[ORB[tid]]])
            for tid in range(len(TRIPLES))
            if tid not in forbidden and not any(e in forb_edges for e in TEDGES[tid])]

def run(tasks, timeout=300):
    inp = [str(len(tasks))]
    for nb, forbidden in tasks:
        rows = rows_for(nb, forbidden)
        inp.append(f"160 {len(rows)} 1 {NODECAP}")
        inp += [f"{tid} 4 " + " ".join(map(str, c)) for tid, c in rows]
    ta = time.time()
    p = subprocess.run([str(HERE / "audit_20261222_0207_dlx")], input="\n".join(inp),
                       capture_output=True, text=True, timeout=timeout)
    wall = time.time() - ta
    assert p.returncode == 0, p.stderr
    lines = [ln for ln in p.stdout.splitlines() if ln.strip()]
    out, i = [], 0
    for nb, forbidden in tasks:
        parts = lines[i].split(); i += 1
        found, nodes, capped = int(parts[1]), int(parts[2]), int(parts[3])
        sol = None
        if found > 0:
            sol = sorted(map(int, lines[i].split())); i += 1
            verify_table(sol, nb, forbidden)
        out.append({"neighbour": nb, "found": found, "nodes": nodes,
                    "capped": bool(capped), "table": sol})
    assert i == len(lines)
    return out, wall

def candidates(nbs):
    ms = [S[central]] + [S[i] for i in nbs]
    return [i for i, s in enumerate(S) if all(s.isdisjoint(m) for m in ms)]

c2 = candidates(base_nbs)
print("second-slot candidates", len(c2), flush=True)
res2, wall2 = run([(nb, used) for nb in c2])
with2 = [r for r in res2 if r["found"] > 0]
cap2 = [r for r in res2 if r["capped"]]
print("second slot: with_tables", len(with2), [r["neighbour"] for r in with2],
      "capped", len(cap2), [r["neighbour"] for r in cap2],
      "nodes", sum(r["nodes"] for r in res2), "wall", round(wall2, 2), flush=True)

configs, third = [], []
for r in with2:
    nbs5 = base_nbs + [r["neighbour"]]
    used5 = used | set(r["table"]); assert len(used5) == 200
    c3 = candidates(nbs5)
    res3, wall3 = run([(nb, used5) for nb in c3])
    with3 = [x for x in res3 if x["found"] > 0]
    cap3 = [x for x in res3 if x["capped"]]
    print("third slot after", r["neighbour"], "candidates", len(c3),
          "with_tables", len(with3), [x["neighbour"] for x in with3],
          "capped", len(cap3), "nodes", sum(x["nodes"] for x in res3),
          "wall", round(wall3, 2), flush=True)
    third.append({"second_neighbour": r["neighbour"], "candidates": len(c3),
                  "with_tables": [x["neighbour"] for x in with3],
                  "capped": [x["neighbour"] for x in cap3],
                  "nodes": sum(x["nodes"] for x in res3), "wall_s": round(wall3, 2)})
    for x in with3:
        nbs6 = nbs5 + [x["neighbour"]]
        tbs6 = base_tbs + [r["table"], x["table"]]
        verify_config(nbs6, tbs6)
        known = any(sorted(nbs6) == sorted(c["neighbours"]) for c in cfgs)
        configs.append({"neighbours": nbs6, "tables": tbs6, "known": known})
        print("CONFIG central", central, "neighbours", nbs6, "known", known, flush=True)

out = {"base_neighbours": base_nbs, "base_tables": base_tbs,
       "second_slot": {"candidates": len(c2),
                       "with_tables": [r["neighbour"] for r in with2],
                       "capped": [r["neighbour"] for r in cap2],
                       "nodes": sum(r["nodes"] for r in res2),
                       "wall_s": round(wall2, 2),
                       "results": res2},
       "third_slot": third, "configs_found": configs,
       "nodecap": NODECAP, "runtime_s": round(time.time() - t0, 2)}
(HERE / "audit_20261222_0207_complete.json").write_text(json.dumps(out, indent=1))
print("configs_found", len(configs), "runtime", out["runtime_s"], "DONE")
