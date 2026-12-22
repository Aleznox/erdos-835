#!/usr/bin/env python3
"""Fresh own-code unit 2026-12-22 00:47 CET.

Previous run: branching on scarcest orbit to depth 3 for all 209
7th-neighbour candidates of the 5 central+6 configs: 209->1049->
4439->16390 nodes, only 27 deaths (all uncoverable-edge at depth 3).
This run: same branching to depth 8 on a stratified sample of 20
cases (4 evenly spaced 7th-neighbour candidates per configuration),
to locate where branches start dying / node peak and estimate cost
of a full own-code exact-cover re-verification per case.
Survival to depth 8 does NOT prove a 7th table exists; deaths are
only the two cheap filters (empty remaining orbit, uncoverable edge).
"""
import json, time
from collections import Counter
from itertools import combinations
from pathlib import Path
HERE = Path(__file__).resolve().parent
t0 = time.time()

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
MAXD = 8; PER_CFG = 4
nodes = Counter(); dead_orbit = Counter(); dead_edge = Counter(); expanded = Counter()
scarcest = {d: Counter() for d in range(MAXD + 1)}
edgemin = {d: Counter() for d in range(MAXD + 1)}
per_case = []
for ci, cfg in enumerate(cfgs):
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
    picks = [alts[round(k * (len(alts) - 1) / (PER_CFG - 1))] for k in range(PER_CFG)]
    for a7 in picks:
        ct0 = time.time()
        forb = S[central] | S[a7]; target = sorted(EDGES - forb); assert len(target) == 120
        eidx = {e: i for i, e in enumerate(target)}
        cand = [i for i in range(len(TRIPLES))
                if i not in used and not any(e in forb for e in TEDGES[i])]
        assert len(cand) == 264
        emask = []; oidx = []
        for i in cand:
            m = 0
            for e in TEDGES[i]:
                m |= 1 << eidx[e]
            emask.append(m); oidx.append(OIDX[ORB[i]])
        n = len(cand); conflict = [0] * n
        for i in range(n):
            cm = 0
            for j in range(n):
                if oidx[j] == oidx[i] or (emask[j] & emask[i]):
                    cm |= 1 << j
            conflict[i] = cm
        full = (1 << 120) - 1
        c_nodes = Counter(); c_dead_o = Counter(); c_dead_e = Counter()
        def dfs(avail, covered, used_orbits, depth):
            nodes[depth] += 1; c_nodes[depth] += 1
            oc = [0] * 40; ec = [0] * 120; a = avail
            while a:
                lsb = a & -a; j = lsb.bit_length() - 1; a ^= lsb
                oc[oidx[j]] += 1; m = emask[j]
                while m:
                    l = m & -m; ec[l.bit_length() - 1] += 1; m ^= l
            rem = [o for o in range(40) if o not in used_orbits]
            if any(oc[o] == 0 for o in rem):
                dead_orbit[depth] += 1; c_dead_o[depth] += 1; return
            unc = full & ~covered
            emin = min((ec[e] for e in range(120) if unc >> e & 1), default=99)
            if emin == 0:
                dead_edge[depth] += 1; c_dead_e[depth] += 1; return
            scarcest[depth][min(oc[o] for o in rem)] += 1
            edgemin[depth][emin] += 1
            if depth == MAXD:
                return
            expanded[depth] += 1
            o_min = min(rem, key=lambda o: (oc[o], o))
            a = avail
            while a:
                lsb = a & -a; j = lsb.bit_length() - 1; a ^= lsb
                if oidx[j] == o_min:
                    dfs(avail & ~conflict[j], covered | emask[j],
                        used_orbits | {o_min}, depth + 1)
        dfs((1 << n) - 1, 0, set(), 0)
        per_case.append({
            "cfg": ci, "central": central, "seventh": a7,
            "alts_total": len(alts),
            "nodes_by_depth": dict(sorted(c_nodes.items())),
            "total_nodes": sum(c_nodes.values()),
            "dead_empty_orbit": dict(sorted(c_dead_o.items())),
            "dead_uncoverable_edge": dict(sorted(c_dead_e.items())),
            "survivors_depth8": c_nodes[MAXD] - c_dead_o[MAXD] - c_dead_e[MAXD],
            "runtime_s": round(time.time() - ct0, 2)})
        print(per_case[-1], flush=True)

tot = [c["total_nodes"] for c in per_case]
out = {"cases_sampled": len(per_case), "per_cfg": PER_CFG, "max_depth": MAXD,
       "runtime_s": round(time.time() - t0, 2),
       "nodes_by_depth": dict(sorted(nodes.items())),
       "branching_factor": {str(d): round(nodes[d + 1] / nodes[d], 3)
                            for d in range(MAXD) if nodes[d]},
       "dead_empty_orbit_by_depth": dict(sorted(dead_orbit.items())),
       "dead_uncoverable_edge_by_depth": dict(sorted(dead_edge.items())),
       "expanded_by_depth": dict(sorted(expanded.items())),
       "scarcest_orbit_size_by_depth": {str(d): dict(sorted(c.items())) for d, c in scarcest.items()},
       "min_edge_coverage_by_depth": {str(d): dict(sorted(c.items())) for d, c in edgemin.items()},
       "cases_with_depth8_survivor": sum(1 for c in per_case if c["survivors_depth8"] > 0),
       "per_case_total_nodes_min_med_max": [min(tot), sorted(tot)[len(tot) // 2], max(tot)],
       "per_case": per_case}
print(json.dumps({k: v for k, v in out.items() if k != "per_case"}, indent=1))
(HERE / "audit_20261222_0047.json").write_text(json.dumps(out, indent=1))
print("DONE")
