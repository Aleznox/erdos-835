#!/usr/bin/env python3
"""Fresh own-code unit 2026-12-22 00:27 CET.

Previous run: for the 5 known central+6 configs, every candidate 7th
neighbour has exactly 264 candidate triples avoiding the 240 used ones,
with 5-6 candidates in the scarcest orbit (orbit filter rules out none).

This run asks whether stronger cheap filters rule any out:
 (a) identity check: triples avoiding central+7th edges, and how many of
     them the 6 used tables block;
 (b) edge filter: for each of the 120 edges a 7th table must cover, how
     many candidates contain it (0 would rule the neighbour out);
 (c) one-step branching: fix each candidate of the scarcest orbit in turn,
     delete conflicting candidates (shared edge or same orbit), and check
     whether any remaining orbit becomes empty or any still-uncovered edge
     becomes uncoverable.  Counts surviving branches.
Survival does NOT prove a 7th table exists; it only measures how deep the
obstruction sits.  Configs are loaded as data and re-verified.
"""
import json
from collections import Counter
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent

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
    rec(set(range(1, p)), set(), ())
    return out

S = [set(m) for m in starters(17)]
assert len(S) == 3857
TRIPLES = list(combinations(range(17), 3))
EDGES = set(combinations(range(17), 2))
TEDGES = [tuple(combinations(t, 2)) for t in TRIPLES]
def orbit(t):
    return min(tuple(sorted((x - a) % 17 for x in t)) for a in t)
ORB = [orbit(t) for t in TRIPLES]
ORBITS = sorted(set(ORB))
assert len(ORBITS) == 40

cfgs = json.load(open(HERE / "central_six_configs.json"))
cfgs = cfgs + json.load(open(HERE / "central_six_configs_cfg3_new.json"))["configs"]
assert len(cfgs) == 5

agg = Counter()
edge_min_dist, orbit_sorted_example = Counter(), None
branch_total = branch_dead_orbit = branch_dead_edge = branch_survive = 0
survive_per_case = []
rows = []
for ci, cfg in enumerate(cfgs):
    central, neigh, tables = cfg["central"], cfg["neighbours"], cfg["tables"]
    matchings = [S[central]] + [S[i] for i in neigh]
    for a, b in combinations(matchings, 2):
        assert a.isdisjoint(b)
    used = set()
    for nb, tb in zip(neigh, tables):
        tris = [TRIPLES[t] for t in tb]
        assert len(set(tb)) == 40
        assert Counter(e for t in tris for e in combinations(t, 2)) == \
            Counter(EDGES - S[central] - S[nb])
        assert Counter(orbit(t) for t in tris) == Counter(ORBITS)
        assert not (used & set(tb))
        used.update(tb)
    assert len(used) == 240
    alts = [i for i, s in enumerate(S)
            if all(s.isdisjoint(m) for m in matchings)]
    for a7 in alts:
        forb = S[central] | S[a7]
        family = [i for i in range(len(TRIPLES))
                  if not any(e in forb for e in TEDGES[i])]
        cand = [i for i in family if i not in used]
        agg[("family", len(family))] += 1
        agg[("blocked_by_used", len(family) - len(cand))] += 1
        agg[("cand", len(cand))] += 1
        target = EDGES - forb
        assert len(target) == 120
        ec = Counter(e for i in cand for e in TEDGES[i])
        assert set(ec) <= target
        emin = min(ec.get(e, 0) for e in target)
        emax = max(ec.get(e, 0) for e in target)
        edge_min_dist[emin] += 1
        agg[("edge_max", emax)] += 1
        oc = Counter(ORB[i] for i in cand)
        assert set(oc) == set(ORBITS)
        if orbit_sorted_example is None:
            orbit_sorted_example = sorted(oc.values())
        # one-step branching on scarcest orbit
        o_min = min(ORBITS, key=lambda o: (oc[o], o))
        surv = 0
        for pick in [i for i in cand if ORB[i] == o_min]:
            branch_total += 1
            rest = [i for i in cand if i != pick and ORB[i] != o_min
                    and not (set(TEDGES[i]) & set(TEDGES[pick]))]
            roc = Counter(ORB[i] for i in rest)
            if any(roc.get(o, 0) == 0 for o in ORBITS if o != o_min):
                branch_dead_orbit += 1
                continue
            uncovered = target - set(TEDGES[pick])
            rec_ = Counter(e for i in rest for e in TEDGES[i])
            if any(rec_.get(e, 0) == 0 for e in uncovered):
                branch_dead_edge += 1
                continue
            branch_survive += 1
            surv += 1
        survive_per_case.append(surv)
    rows.append({"cfg": ci, "central": central, "alts": len(alts)})
    print(rows[-1], flush=True)

out = {
    "cases": sum(r["alts"] for r in rows),
    "family_blocked_cand": {str(k): v for k, v in sorted(agg.items())},
    "edge_min_distribution": dict(sorted(edge_min_dist.items())),
    "orbit_counts_sorted_example": orbit_sorted_example,
    "branch_total": branch_total,
    "branch_dead_empty_orbit": branch_dead_orbit,
    "branch_dead_uncoverable_edge": branch_dead_edge,
    "branch_survive_one_step": branch_survive,
    "survive_per_case_distribution": dict(sorted(Counter(survive_per_case).items())),
    "rows": rows,
}
print(json.dumps(out, indent=1))
(HERE / "audit_20261222_0027.json").write_text(json.dumps(out, indent=1))
print("DONE")
