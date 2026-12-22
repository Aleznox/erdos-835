#!/usr/bin/env python3
"""Affine symmetry check: stabilizer of central starter (and cfg3) in AGL(1,17).
Trivial stabilizer => no symmetry grouping of the 102 alternatives this way."""
import json
from itertools import combinations
from pathlib import Path
H = Path(__file__).resolve().parent
def gen():
    out = []
    def rec(free, used, chosen):
        if not free: out.append(frozenset(chosen)); return
        x = min(free)
        for y in sorted(free - {x}):
            d = min((y - x) % 17, (x - y) % 17)
            if d not in used: rec(free - {x, y}, used | {d}, chosen + [(x, y)])
    rec(set(range(1, 17)), set(), []); return out
S = gen(); CENTRAL = 1121
TRIPLES = list(combinations(range(17), 3)); TIDX = {t: i for i, t in enumerate(TRIPLES)}
cfgs = json.loads((H / "central_six_configs.json").read_text()) + \
    json.loads((H / "central_six_configs_cfg3_new.json").read_text())["configs"]
cfg = cfgs[3]; neigh, tables = cfg["neighbours"], cfg["tables"]
pairs = {(frozenset(tuple(sorted(e)) for e in S[nb]), frozenset(tb))
         for nb, tb in zip(neigh, tables)}
central = frozenset(tuple(sorted(e)) for e in S[CENTRAL])
def img_st(st, a, b):
    return frozenset(tuple(sorted(((a*x+b) % 17, (a*y+b) % 17))) for x, y in st)
def img_tb(tb, a, b):
    return frozenset(TIDX[tuple(sorted((a*x+b) % 17 for x in TRIPLES[t]))] for t in tb)
stab_central = [(a, b) for a in range(1, 17) for b in range(17)
                if img_st(central, a, b) == central]
stab_cfg3 = [(a, b) for a, b in stab_central
             if {(img_st(st, a, b), img_tb(tb, a, b)) for st, tb in pairs} == pairs]
print("affine stabilizer central:", stab_central)
print("affine stabilizer central+cfg3:", stab_cfg3)
assert stab_central == [(1, 0)] and stab_cfg3 == [(1, 0)]
print("DONE trivial stabilizer: no affine symmetry grouping")
