#!/usr/bin/env python3
"""Fresh independent check (2026-12-22 00:17 run), written from definitions.

Re-derives starters(17) with own recursion, loads the 5 known central+6
configurations as DATA only, verifies each from definitions, then for every
starter disjoint from central+6 neighbours (candidate 7th neighbour) counts
candidate triples avoiding the 240 used triples, overall and per orbit.
A 7th table needs exactly one triple per orbit, so an orbit with zero
candidates would rule that neighbour out without search; counts >0 do not
prove a 7th table exists.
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
print("starters(17) re-derived:", len(S))
TRIPLES = list(combinations(range(17), 3))
EDGES = set(combinations(range(17), 2))
def orbit(t):
    return min(tuple(sorted((x - a) % 17 for x in t)) for a in t)
ORBITS = sorted({orbit(t) for t in TRIPLES})
assert len(ORBITS) == 40

cfgs = json.load(open(HERE / "central_six_configs.json"))
cfgs = cfgs + json.load(open(HERE / "central_six_configs_cfg3_new.json"))["configs"]
print("configurations loaded:", len(cfgs))
summary = []
for ci, cfg in enumerate(cfgs):
    central, neigh, tables = cfg["central"], cfg["neighbours"], cfg["tables"]
    matchings = [S[central]] + [S[i] for i in neigh]
    for a, b in combinations(matchings, 2):
        assert a.isdisjoint(b)
    used = set()
    for nb, tb in zip(neigh, tables):
        tris = [TRIPLES[t] for t in tb]
        assert len(tb) == 40 and len(set(tb)) == 40
        assert Counter(e for t in tris for e in combinations(t, 2)) == \
            Counter(EDGES - S[central] - S[nb])
        assert Counter(orbit(t) for t in tris) == Counter(ORBITS)
        assert not (used & set(tb))
        used.update(tb)
    assert len(used) == 240
    # orbit multiplicity in union: exactly 6 per orbit (one per table)
    assert set(Counter(orbit(TRIPLES[t]) for t in used).values()) == {6}
    alts = [i for i, s in enumerate(S)
            if all(s.isdisjoint(m) for m in matchings)]
    cand_counts, min_orbit = [], []
    for a7 in alts:
        forb = S[central] | S[a7]
        cand = [t for i, t in enumerate(TRIPLES)
                if i not in used
                and not any(e in forb for e in combinations(t, 2))]
        cand_counts.append(len(cand))
        oc = Counter(orbit(t) for t in cand)
        min_orbit.append(min(oc.get(o, 0) for o in ORBITS))
    row = {"cfg": ci, "central": central, "neighbours": neigh,
           "seventh_alternatives": len(alts),
           "cand_min": min(cand_counts), "cand_max": max(cand_counts),
           "cand_mean": round(sum(cand_counts) / len(cand_counts), 2),
           "min_orbit_distribution": dict(sorted(Counter(min_orbit).items())),
           "neighbours_ruled_out_by_empty_orbit": sum(1 for m in min_orbit if m == 0)}
    summary.append(row)
    print(row)
(HERE / "audit_20261222_0017.json").write_text(json.dumps(summary, indent=1))
print("ALL 5 CONFIGS VERIFIED FROM DEFINITIONS")
