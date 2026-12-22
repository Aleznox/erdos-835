#!/usr/bin/env python3
"""14:27 run: low-cap DLX survivor filter (sound necessary condition).
For an alternative (alt table + 2 kept = 3 neighbours) to complete to
central+6, the 3 added neighbours must be pairwise starter-disjoint and
each must have a table avoiding the 120 forbidden triples.  At a low node
cap, a candidate is a SURVIVOR if DLX finds a table or caps out (unknown);
proved-empty candidates are soundly discarded.  Necessary condition: the
survivor graph (edge = starters disjoint) contains a triangle.  No triangle
=> alternative cannot complete (sound).  Triangle => inconclusive.
Ground truth: samples 0-3 closed exhaustively (no completion), sample 4
partial, positive control = original cfg3 kept [2283,926,3592] (completion
[2877,3176,678] exists).  One run at cap 200k; outcomes at any smaller cap
are derived exactly from (found, nodes, capped) by determinism.
Tables found are reverified from definitions."""
import json, subprocess, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIN = HERE / "audit_20261222_1407_dlx"  # inspected DLX, nodecap semantics known
T0 = time.time(); P = 17; CENTRAL = 1121; CAP = 200_000

def gen_starters():
    out = []
    def rec(free, used, chosen):
        if not free:
            out.append(frozenset(chosen)); return
        x = min(free)
        for y in sorted(free - {x}):
            d = min((y - x) % P, (x - y) % P)
            if d not in used:
                rec(free - {x, y}, used | {d}, chosen + [(x, y)])
    rec(set(range(1, P)), set(), []); return out

S = gen_starters(); assert len(S) == 3857
TRIPLES = list(combinations(range(P), 3))
ALL_EDGES = frozenset(combinations(range(P), 2))
TRI_EDGES = [tuple(combinations(t, 2)) for t in TRIPLES]
def orbit_key(t):
    return min(tuple(sorted((x - a) % P for x in t)) for a in t)
ORBITS = sorted({orbit_key(t) for t in TRIPLES}); assert len(ORBITS) == 40
OIDX = {o: i for i, o in enumerate(ORBITS)}
TRI_ORBIT = [OIDX[orbit_key(t)] for t in TRIPLES]

def check_table(tb, nb, forbidden):
    assert len(tb) == 40 and len(set(tb)) == 40
    assert not (set(tb) & set(forbidden))
    assert Counter(e for tid in tb for e in TRI_EDGES[tid]) == \
        Counter(ALL_EDGES - S[CENTRAL] - S[nb])
    assert Counter(TRI_ORBIT[tid] for tid in tb) == Counter(range(40))

def check_config(nbs, tbs):
    for a, b in combinations([S[CENTRAL]] + [S[i] for i in nbs], 2):
        assert a.isdisjoint(b)
    used = set()
    for nb, tb in zip(nbs, tbs):
        check_table(tb, nb, used); used |= set(tb)
    assert len(used) == 40 * len(nbs)

cfgs = json.loads((HERE / "central_six_configs.json").read_text()) + \
    json.loads((HERE / "central_six_configs_cfg3_new.json").read_text())["configs"]
cfg = cfgs[3]; assert cfg["central"] == CENTRAL
neigh, tables = cfg["neighbours"], cfg["tables"]
assert neigh == [2283, 926, 3592, 2877, 3176, 678]
check_config(neigh, tables)

seen = {}
for h in (0, 1):
    for entry in json.loads((HERE / f"central_bigmove_cfg3_chunk{h}.json")
                            .read_text())["results"]:
        for alt in entry["alternative_tables"]:
            key = (entry["rechoose"], tuple(alt))
            if key not in seen:
                check_table(list(alt), neigh[entry["rechoose"]], set())
                seen[key] = {i: len(set(alt) & set(tables[i]))
                             for i in range(6) if i != entry["rechoose"]}
ranked = sorted(seen.items(),
                key=lambda kv: (-sum(1 for v in kv[1].values() if v == 0),
                                sum(kv[1].values()), kv[0][0]))
sample = [((k, alt), ov) for (k, alt), ov in ranked
          if sum(1 for v in ov.values() if v == 0) == 2]
assert len(sample) == 102

def setup(idx):
    (k, alt), ov = sample[idx]
    kept_idx = [k] + [i for i, v in ov.items() if v == 0]
    kept_nbs = [neigh[i] for i in kept_idx]
    kept_tbs = [list(alt)] + [tables[i] for i in kept_idx[1:]]
    check_config(kept_nbs, kept_tbs)
    forbidden = set().union(*[set(t) for t in kept_tbs])
    assert len(forbidden) == 120
    return kept_nbs, forbidden

def candidates_for(nbs):
    ms = [S[CENTRAL]] + [S[i] for i in nbs]
    return [i for i, s in enumerate(S) if all(s.isdisjoint(m) for m in ms)]

def rows_for(nb, forb):
    blocked = S[CENTRAL] | S[nb]
    target = sorted(ALL_EDGES - blocked)
    eidx = {e: i for i, e in enumerate(target)}
    return [(tid, [eidx[e] for e in TRI_EDGES[tid]] + [120 + TRI_ORBIT[tid]])
            for tid in range(len(TRIPLES))
            if tid not in forb
            and not any(e in blocked for e in TRI_EDGES[tid])]

def run_batch(tasks):
    lines = [str(len(tasks))]
    for nb, forb in tasks:
        rows = rows_for(nb, forb)
        lines.append(f"160 {len(rows)} 1 {CAP}")
        lines += [f"{tid} 4 " + " ".join(map(str, c)) for tid, c in rows]
    p = subprocess.run([str(BIN)], input="\n".join(lines),
                       capture_output=True, text=True, timeout=900)
    assert p.returncode == 0, p.stderr
    out, pos, results = [l for l in p.stdout.splitlines() if l.strip()], 0, []
    for nb, forb in tasks:
        head = out[pos].split(); pos += 1
        assert head[0] == "RESULT"
        found, nodes, capped = int(head[1]), int(head[2]), bool(int(head[3]))
        sols = []
        for _ in range(min(found, 64)):
            sol = sorted(map(int, out[pos].split())); pos += 1
            check_table(sol, nb, forb); sols.append(sol)
        results.append({"neighbour": nb, "found": found, "nodes": nodes,
                        "capped": capped})
    assert pos == len(out)
    return results

def run_parallel(tasks, workers=4):
    groups = [tasks[i::workers] for i in range(workers) if tasks[i::workers]]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        parts = list(ex.map(run_batch, groups))
    by = {r["neighbour"]: r for part in parts for r in part}
    return [by[nb] for nb, _ in tasks]

def status_at(r, cap):
    """Exact outcome the same deterministic DLX would give at a smaller cap."""
    if r["nodes"] <= cap:
        return "table" if r["found"] else "empty"
    return "capped"

def graph_stats(survivors):
    adj = {a: {b for b in survivors if b != a and S[a].isdisjoint(S[b])}
           for a in survivors}
    triangles = 0; example = None
    for a, b in combinations(sorted(survivors), 2):
        if b in adj[a]:
            common = [c for c in adj[a] & adj[b] if c > b]
            triangles += len(common)
            if common and example is None:
                example = [a, b, common[0]]
    # greedy lower bound on max clique (exact not needed: triangle is the test)
    best = []
    for a in sorted(survivors, key=lambda x: -len(adj[x])):
        clique = [a]; cand = set(adj[a])
        while cand:
            v = max(cand, key=lambda x: len(adj[x] & cand))
            clique.append(v); cand &= adj[v]
        if len(clique) > len(best):
            best = clique
    return {"edges": sum(len(v) for v in adj.values()) // 2,
            "triangles": triangles, "triangle_example": example,
            "greedy_clique_lb": sorted(best)}

cases = []
for idx in range(5):
    kept, forb = setup(idx)
    cases.append((f"sample{idx}", kept, forb))
pos_kept = neigh[:3]
pos_forb = set().union(*[set(t) for t in tables[:3]])
assert len(pos_forb) == 120
cases.append(("positive_cfg3", pos_kept, pos_forb))

out = {"cap": CAP, "cases": {}, "runtime_s": None}
for name, kept, forb in cases:
    cands = candidates_for(kept)
    t = time.time()
    res = run_parallel([(nb, forb) for nb in cands])
    entry = {"kept": kept, "candidates": len(cands),
             "nodes_total": sum(r["nodes"] for r in res),
             "wall_s": round(time.time() - t, 2), "by_cap": {}, "results": res}
    for cap in (10_000, 50_000, 200_000):
        st = [status_at(r, cap) for r in res]
        surv = [r["neighbour"] for r, s in zip(res, st) if s != "empty"]
        entry["by_cap"][str(cap)] = {
            "table": st.count("table"), "proved_empty": st.count("empty"),
            "capped": st.count("capped"), "survivors": len(surv),
            **graph_stats(surv)}
        print(name, "cap", cap, entry["by_cap"][str(cap)], flush=True)
    out["cases"][name] = entry
    out["runtime_s"] = round(time.time() - T0, 2)
    (HERE / "audit_20261222_1427.json").write_text(json.dumps(out, indent=1))
print("runtime", out["runtime_s"], "DONE")
