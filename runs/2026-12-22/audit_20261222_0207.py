#!/usr/bin/env python3
"""Fresh own-code unit 2026-12-22 02:07 CET.
Next step from 01:57: replace naive Algorithm X with proper dancing
links (audit_20261222_0207_dlx.c, same protocol/column choice),
revalidate on the same positive/negative controls, benchmark nodes/s
against the old searcher on the 8-candidate probe at cap 200k, then
rerun those 8 candidates at cap 5M. Capped = unknown, never empty.
Every table found reverified from definitions."""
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

# alternative tables of cfg3 (bigmove chunks), as in 01:47/01:57
seen = {}
for h in (0, 1):
    for t in json.load(open(HERE / f"central_bigmove_cfg3_chunk{h}.json"))["results"]:
        for alt in t["alternative_tables"]:
            key = (t["rechoose"], tuple(alt))
            if key not in seen:
                verify_table(list(alt), neigh[t["rechoose"]], set())
                seen[key] = {i: len(set(alt) & set(tables[i])) for i in range(6) if i != t["rechoose"]}
assert len(seen) == 107
ranked = sorted(seen.items(), key=lambda kv: (-sum(1 for v in kv[1].values() if v == 0),
                                              sum(kv[1].values()), kv[0][0]))

def rows_for(nb, forbidden):
    forb_edges = S[central] | S[nb]
    target = sorted(EDGES - forb_edges); eidx = {e: i for i, e in enumerate(target)}
    rows = []
    for tid in range(len(TRIPLES)):
        if tid in forbidden or any(e in forb_edges for e in TEDGES[tid]): continue
        rows.append((tid, [eidx[e] for e in TEDGES[tid]] + [120 + OIDX[ORB[tid]]]))
    return rows

def run(binary, tasks, nodecap, timeout=240):
    """tasks: list of (nb, forbidden). One process, timed."""
    inp = [str(len(tasks))]
    for nb, forbidden in tasks:
        rows = rows_for(nb, forbidden)
        inp.append(f"160 {len(rows)} 1 {nodecap}")
        inp += [f"{tid} 4 " + " ".join(map(str, c)) for tid, c in rows]
    ta = time.time()
    p = subprocess.run([str(HERE / binary)], input="\n".join(inp),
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

# --- controls (same as 01:57) ---
forb_pos = set().union(*[set(tables[i]) for i in range(1, 6)])
(kA, altA), ovA = ranked[0]
keptA = [kA] + [i for i, v in ovA.items() if v == 0]
forb_neg = set(altA).union(*[set(tables[i]) for i in keptA[1:]])
ctrl, ctrl_s = run("audit_20261222_0207_dlx",
                   [(neigh[0], forb_pos), (105, forb_neg)], 5_000_000)
print("controls new pos", ctrl[0]["found"], ctrl[0]["nodes"],
      "neg", ctrl[1]["found"], ctrl[1]["nodes"], "capped", ctrl[1]["capped"],
      "wall", round(ctrl_s, 3), flush=True)
assert ctrl[0]["found"] == 1 and not ctrl[0]["capped"]
assert ctrl[1]["found"] == 0 and not ctrl[1]["capped"]
# old verdicts were pos 1 (18370 nodes), neg 0 (214005 nodes, uncapped)

# --- probe setup: alt sample 0 of the 102, first 8 candidates ---
sample = [(k, alt, ov) for (k, alt), ov in ranked
          if sum(1 for v in ov.values() if v == 0) == 2]
assert len(sample) == 102
k, alt, ov = sample[0]
kept_idx = [k] + [i for i, v in ov.items() if v == 0]
kept_nbs = [neigh[i] for i in kept_idx]
forbidden = set(alt).union(*[set(tables[i]) for i in kept_idx[1:]])
assert len(forbidden) == 120
omitted = [neigh[i] for i, v in ov.items() if v > 0]
ms = [S[central]] + [S[i] for i in kept_nbs]
cands = [i for i, s in enumerate(S) if all(s.isdisjoint(m) for m in ms)]
cands.sort(key=lambda nb: (nb not in omitted, nb))
assert cands[:8] == [926, 2877, 3592, 0, 2, 7, 88, 94]
print("alt0 rechoose", k, "kept", kept_nbs, "candidates", len(cands), flush=True)
probe_tasks = [(nb, forbidden) for nb in cands[:8]]

bench, bench_s = run("audit_20261222_0207_dlx", probe_tasks, 200_000)
bn = sum(r["nodes"] for r in bench)
print("bench cap200k nodes", bn, "wall", round(bench_s, 3),
      "nodes/s", round(bn / bench_s), "found", [r["found"] for r in bench],
      "capped", [r["capped"] for r in bench], flush=True)

probe, probe_s = run("audit_20261222_0207_dlx", probe_tasks, 5_000_000)
pn = sum(r["nodes"] for r in probe)
for r in probe:
    print("probe5M", r["neighbour"], "found", r["found"], "nodes", r["nodes"],
          "capped", r["capped"], flush=True)
print("probe5M total nodes", pn, "wall", round(probe_s, 3),
      "nodes/s", round(pn / probe_s), flush=True)

out = {"controls": {"positive": ctrl[0], "negative": ctrl[1], "wall_s": round(ctrl_s, 3),
                    "old_positive_nodes": 18370, "old_negative_nodes": 214005},
       "alt_sample_index": 0, "rechoose": k, "kept_neighbours": kept_nbs,
       "candidates_total": len(cands),
       "bench_cap200k": {"results": bench, "wall_s": round(bench_s, 3),
                         "nodes_per_s": round(bn / bench_s),
                         "old_wall_s_8_separate": 5.04},
       "probe_cap5M": {"results": probe, "wall_s": round(probe_s, 3),
                       "nodes_per_s": round(pn / probe_s)},
       "runtime_s": round(time.time() - t0, 2)}
(HERE / "audit_20261222_0207.json").write_text(json.dumps(out, indent=1))
print("DONE", out["runtime_s"])
