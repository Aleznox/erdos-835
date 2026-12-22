#!/usr/bin/env python3
"""15:07 run probes: plain MILP and mod-p consistency as table filters.
MILP: scipy/HiGHS binary exact cover (360 vars, 160 equalities, objective
0, 30 s limit) on sample4 empty 1643 and sample4 table 1672.
Mod-p: A x = 1 (mod p) consistency for p in 2,3,5,7,11,13 on the 9
known-truth candidates; inconsistency would soundly discard a candidate.
Setup code copied from audit_20261222_1437.py (definitions unchanged).
"""
import json, random, subprocess, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIN = HERE / "audit_20261222_1437_dlx"
T0 = time.time(); P = 17; CENTRAL = 1121; CAP = 6_000_000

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

def rows_for(nb, forb):
    blocked = S[CENTRAL] | S[nb]
    target = sorted(ALL_EDGES - blocked)
    eidx = {e: i for i, e in enumerate(target)}
    return [(tid, [eidx[e] for e in TRI_EDGES[tid]] + [120 + TRI_ORBIT[tid]])
            for tid in range(len(TRIPLES))
            if tid not in forb
            and not any(e in blocked for e in TRI_EDGES[tid])]

# (case, neighbour, truth) ; truth: 'empty' proved, 'table' exists
_, forb0 = setup(0)
_, forb4 = setup(4)
pos_forb = set().union(*[set(t) for t in tables[:3]])
TASKS = [("sample4", 1643, "empty", forb4), ("sample4", 1645, "empty", forb4),
         ("sample4", 1651, "empty", forb4), ("sample4", 1655, "empty", forb4),
         ("sample4", 1672, "table", forb4), ("sample4", 1757, "table", forb4),
         ("positive_cfg3", 2877, "table", pos_forb),
         ("positive_cfg3", 3176, "table", pos_forb),
         ("sample0", 7, "table", forb0)]


import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy import sparse

def consistent_mod(rows, p):
    n = len(rows); M = np.zeros((160, n + 1), dtype=int)
    for j, (tid, cols) in enumerate(rows):
        for col in cols: M[col, j] = 1
    M[:, n] = 1
    r = 0
    for c in range(n):
        piv = next((i for i in range(r, 160) if M[i, c] % p), None)
        if piv is None: continue
        M[[r, piv]] = M[[piv, r]]
        M[r] = (M[r] * pow(int(M[r, c]), -1, p)) % p
        for i in range(160):
            if i != r and M[i, c] % p:
                M[i] = (M[i] - M[i, c] * M[r]) % p
        r += 1
        if r == 160: break
    incons = any(all(M[i, c] % p == 0 for c in range(n)) and M[i, n] % p
                 for i in range(160))
    return r, not incons

mod_results = []
for case, nb, truth, forb in TASKS:
    rows = rows_for(nb, forb)
    res = {str(p): consistent_mod(rows, p) for p in (2, 3, 5, 7, 11, 13)}
    mod_results.append({"case": case, "neighbour": nb, "truth": truth,
                        "rank_consistent": {p: list(v) for p, v in res.items()}})
    print("modp", case, nb, truth, res, flush=True)

milp_results = []
for case, nb, truth, forb in [TASKS[0], TASKS[4]]:
    rows = rows_for(nb, forb); n = len(rows)
    r, c, d = [], [], []
    for j, (tid, cols) in enumerate(rows):
        for col in cols: r.append(col); c.append(j); d.append(1.0)
    A = sparse.csr_matrix((d, (r, c)), shape=(160, n))
    t0 = time.time()
    res = milp(c=np.zeros(n), integrality=np.ones(n), bounds=Bounds(0, 1),
               constraints=LinearConstraint(A, lb=np.ones(160), ub=np.ones(160)),
               options={"time_limit": 30.0, "mip_rel_gap": 0.0})
    wall = round(time.time() - t0, 2)
    if res.x is not None and res.status == 0:
        sol = [rows[j][0] for j in range(n) if res.x[j] > 0.5]
        check_table(sol, nb, forb)
    milp_results.append({"case": case, "neighbour": nb, "truth": truth,
                         "rows": n, "status": int(res.status),
                         "message": str(res.message), "wall_s": wall})
    print("milp", case, nb, truth, "status", res.status, res.message,
          "wall", wall, flush=True)

out = {"modp": mod_results, "milp": milp_results,
       "runtime_s": round(time.time() - T0, 2)}
(HERE / "audit_20261222_1507_probes.json").write_text(json.dumps(out, indent=1))
print("runtime", out["runtime_s"], "DONE")
