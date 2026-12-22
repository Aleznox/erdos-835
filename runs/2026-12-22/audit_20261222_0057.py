#!/usr/bin/env python3
"""Fresh own-code unit 2026-12-22 00:57 CET.

Previous run: scarcest-orbit branching to depth 8 on 20 cases,
164630 nodes at depth 8, branching factor still 1.93, ~2.3 s/case
rescanning all candidates at every node.
This run: (1) incremental orbit/edge counts (mutable arrays updated
only for candidates removed by a choice, O(1) death checks via
bad-orbit/bad-edge counters), validated by reproducing the depth-8
node/death counts of audit_20261222_0047.json on the same 20 cases;
(2) same branching to depth 16 on 4 cases (first sampled 7th
neighbour of configs 0,1,2,4) to locate the node peak and estimate
full exact-cover cost per case. Survival does NOT prove a 7th table
exists; reaching depth 40 would.
"""
import json, sys, time
from collections import Counter
from itertools import combinations
from pathlib import Path
HERE = Path(__file__).resolve().parent
t0 = time.time()
sys.setrecursionlimit(10000)

def starters(p):
    out = []
    def rec(V, D, M):
        if not V:
            out.append(M); return
        x = min(V)
        for y in sorted(V - {x}):
            d = min(y - x, p + x - y)
            if d not in D:
                rec(V - {x, y}, D | {d}, M + ((x, y),))
    rec(set(range(1, p)), set(), ()); return out

S = [set(m) for m in starters(17)]; assert len(S) == 3857
TRIPLES = list(combinations(range(17), 3)); EDGES = set(combinations(range(17), 2))
TEDGES = [tuple(combinations(t, 2)) for t in TRIPLES]
def orbit(t):
    return min(tuple(sorted((x - a) % 17 for x in t)) for a in t)
ORB = [orbit(t) for t in TRIPLES]; ORBITS = sorted(set(ORB)); assert len(ORBITS) == 40
OIDX = {o: i for i, o in enumerate(ORBITS)}
cfgs = json.load(open(HERE / "central_six_configs.json")) + \
       json.load(open(HERE / "central_six_configs_cfg3_new.json"))["configs"]
assert len(cfgs) == 5

def prepare(cfg):
    central, neigh, tables = cfg["central"], cfg["neighbours"], cfg["tables"]
    matchings = [S[central]] + [S[i] for i in neigh]
    for a, b in combinations(matchings, 2):
        assert a.isdisjoint(b)
    used = set()
    for nb, tb in zip(neigh, tables):
        tris = [TRIPLES[t] for t in tb]; assert len(set(tb)) == 40
        assert Counter(e for t in tris for e in combinations(t, 2)) == Counter(EDGES - S[central] - S[nb])
        assert Counter(orbit(t) for t in tris) == Counter(ORBITS)
        assert not (used & set(tb)); used.update(tb)
    assert len(used) == 240
    alts = [i for i, s in enumerate(S) if all(s.isdisjoint(m) for m in matchings)]
    return central, used, alts

def run_case(central, used, a7, maxd):
    forb = S[central] | S[a7]; target = sorted(EDGES - forb); assert len(target) == 120
    eidx = {e: i for i, e in enumerate(target)}
    cand = [i for i in range(len(TRIPLES))
            if i not in used and not any(e in forb for e in TEDGES[i])]
    assert len(cand) == 264
    n = len(cand)
    cedges = [tuple(eidx[e] for e in TEDGES[i]) for i in cand]
    corb = [OIDX[ORB[i]] for i in cand]
    emask = []
    for es in cedges:
        m = 0
        for e in es: m |= 1 << e
        emask.append(m)
    conflict = [0] * n
    for i in range(n):
        cm = 0
        for j in range(n):
            if corb[j] == corb[i] or (emask[j] & emask[i]):
                cm |= 1 << j
        conflict[i] = cm
    oc = [0] * 40; ec = [0] * 120
    for j in range(n):
        oc[corb[j]] += 1
        for e in cedges[j]: ec[e] += 1
    assert all(v > 0 for v in oc) and all(v > 0 for v in ec)
    used_orb = [False] * 40; covered = [False] * 120
    bad = [0, 0]  # remaining orbits with oc==0, uncovered edges with ec==0
    nodes = Counter(); dead_o = Counter(); dead_e = Counter()
    scarcest = {d: Counter() for d in range(maxd + 1)}
    solution = []

    def dfs(avail, depth, chosen):
        nodes[depth] += 1
        if bad[0]:
            dead_o[depth] += 1; return
        if bad[1]:
            dead_e[depth] += 1; return
        if depth == 40:
            solution.append(list(chosen)); return
        # scarcest remaining orbit
        o_min = -1; best = 10 ** 9
        for o in range(40):
            if not used_orb[o] and oc[o] < best:
                best = oc[o]; o_min = o
        scarcest[depth][best] += 1
        if depth == maxd:
            return
        a = avail
        while a:
            lsb = a & -a; j = lsb.bit_length() - 1; a ^= lsb
            if corb[j] != o_min:
                continue
            removed = avail & conflict[j]
            used_orb[o_min] = True
            for e in cedges[j]: covered[e] = True
            r = removed
            while r:
                l = r & -r; k = l.bit_length() - 1; r ^= l
                o = corb[k]; oc[o] -= 1
                if oc[o] == 0 and not used_orb[o]: bad[0] += 1
                for e in cedges[k]:
                    ec[e] -= 1
                    if ec[e] == 0 and not covered[e]: bad[1] += 1
            chosen.append(cand[j])
            dfs(avail & ~conflict[j], depth + 1, chosen)
            chosen.pop()
            r = removed
            while r:
                l = r & -r; k = l.bit_length() - 1; r ^= l
                o = corb[k]
                if oc[o] == 0 and not used_orb[o]: bad[0] -= 1
                oc[o] += 1
                for e in cedges[k]:
                    if ec[e] == 0 and not covered[e]: bad[1] -= 1
                    ec[e] += 1
            for e in cedges[j]: covered[e] = False
            used_orb[o_min] = False
    dfs((1 << n) - 1, 0, [])
    assert bad == [0, 0]
    return {"nodes_by_depth": dict(sorted(nodes.items())),
            "total_nodes": sum(nodes.values()),
            "dead_empty_orbit": dict(sorted(dead_o.items())),
            "dead_uncoverable_edge": dict(sorted(dead_e.items())),
            "scarcest_orbit_size_by_depth": {str(d): dict(sorted(c.items())) for d, c in scarcest.items() if c},
            "solution_depth40": solution}

prepared = [prepare(cfg) for cfg in cfgs]
PER_CFG = 4
picks = []
for ci, (central, used, alts) in enumerate(prepared):
    picks.append([alts[round(k * (len(alts) - 1) / (PER_CFG - 1))] for k in range(PER_CFG)])

# Phase 1: validate incremental code against 0047 depth-8 counts.
prev = json.load(open(HERE / "audit_20261222_0047.json"))
vt0 = time.time(); val_nodes = Counter(); val_do = Counter(); val_de = Counter()
for ci, (central, used, alts) in enumerate(prepared):
    for a7 in picks[ci]:
        r = run_case(central, used, a7, 8)
        for d, v in r["nodes_by_depth"].items(): val_nodes[d] += v
        for d, v in r["dead_empty_orbit"].items(): val_do[d] += v
        for d, v in r["dead_uncoverable_edge"].items(): val_de[d] += v
def norm(d): return {int(k): v for k, v in d.items()}
validation = {
    "nodes_match_0047": dict(val_nodes) == norm(prev["nodes_by_depth"]),
    "dead_orbit_match_0047": dict(val_do) == norm(prev["dead_empty_orbit_by_depth"]),
    "dead_edge_match_0047": dict(val_de) == norm(prev["dead_uncoverable_edge_by_depth"]),
    "runtime_s_20_cases_depth8": round(time.time() - vt0, 2),
    "prev_runtime_s_total_0047": prev["runtime_s"]}
print("VALIDATION", json.dumps(validation), flush=True)
assert validation["nodes_match_0047"] and validation["dead_orbit_match_0047"] \
    and validation["dead_edge_match_0047"]

# Phase 2: depth 16, first pick of configs 0,1,2,4; checkpoint per case.
out = {"validation": validation, "max_depth": 16, "per_case": []}
for ci in (0, 1, 2, 4):
    central, used, alts = prepared[ci]; a7 = picks[ci][0]
    ct0 = time.time()
    r = run_case(central, used, a7, 16)
    case = {"cfg": ci, "central": central, "seventh": a7, "alts_total": len(alts),
            "runtime_s": round(time.time() - ct0, 2), **r}
    case["survivors_depth16"] = (r["nodes_by_depth"].get(16, 0)
        - r["dead_empty_orbit"].get(16, 0) - r["dead_uncoverable_edge"].get(16, 0))
    out["per_case"].append(case)
    print("CASE", json.dumps({k: case[k] for k in
          ("cfg", "seventh", "runtime_s", "total_nodes", "survivors_depth16")}), flush=True)
    print(" nodes", case["nodes_by_depth"], flush=True)
    (HERE / "audit_20261222_0057.json").write_text(json.dumps(out, indent=1))

agg = Counter(); agg_do = Counter(); agg_de = Counter()
for c in out["per_case"]:
    for d, v in c["nodes_by_depth"].items(): agg[int(d)] += v
    for d, v in c["dead_empty_orbit"].items(): agg_do[int(d)] += v
    for d, v in c["dead_uncoverable_edge"].items(): agg_de[int(d)] += v
out["nodes_by_depth_4cases"] = dict(sorted(agg.items()))
out["branching_factor"] = {str(d): round(agg[d + 1] / agg[d], 3) for d in range(16) if agg[d]}
out["dead_empty_orbit_by_depth"] = dict(sorted(agg_do.items()))
out["dead_uncoverable_edge_by_depth"] = dict(sorted(agg_de.items()))
out["runtime_s"] = round(time.time() - t0, 2)
(HERE / "audit_20261222_0057.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: out[k] for k in ("nodes_by_depth_4cases", "branching_factor",
      "dead_empty_orbit_by_depth", "dead_uncoverable_edge_by_depth", "runtime_s")}, indent=1))
print("DONE")
