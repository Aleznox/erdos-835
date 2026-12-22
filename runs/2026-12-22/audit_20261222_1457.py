#!/usr/bin/env python3
"""LP-relaxation filter test (counting/moment invariant, no per-candidate search).

Necessary conditions for completing an alternative (kept 3 neighbours+tables,
need 3 more pairwise-disjoint neighbours each with a 40-triple table, tables
pairwise disjoint and disjoint from kept 120 triples):
 variables x[c,t]>=0 (candidate c uses triple t), y[c] in [0,1] (c selected)
 sum y = 3
 per c,orbit: sum_{t in orbit} x[c,t] = y[c]          (one triple per orbit)
 per c,edge e not in central|c: sum_{t ni e} x[c,t] = y[c]  (exact edge cover)
 per triple t: sum_c x[c,t] <= 1                      (tables disjoint)
 per edge e: sum_{c ni e} y[c] <= 1                   (neighbours pairwise disjoint)
Any true completion gives a feasible integer point, so LP infeasibility
soundly discards an alternative. Tested on samples 0-3 (closed, no completion),
sample 4 (partial, unknown) and positive control cfg3 kept[2283,926,3592]
(known completion exists -> must be feasible, sanity check).
"""
import json, time
from collections import Counter
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy import sparse

HERE = Path(__file__).resolve().parent
P = 17; CENTRAL = 1121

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
ALL_EDGES = list(combinations(range(P), 2))
EIDX = {e: i for i, e in enumerate(ALL_EDGES)}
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
        Counter(set(ALL_EDGES) - S[CENTRAL] - S[nb])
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
cfg = cfgs[3]; neigh, tables = cfg["neighbours"], cfg["tables"]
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
    return kept_nbs, set().union(*[set(t) for t in kept_tbs])

def candidates_for(nbs):
    ms = [S[CENTRAL]] + [S[i] for i in nbs]
    return [i for i, s in enumerate(S) if all(s.isdisjoint(m) for m in ms)]

def solve_case(case):
    name, kept_nbs, forbidden = case
    t0 = time.time()
    cands = candidates_for(kept_nbs)
    # variables: x list then y per candidate
    x_index = {}
    xs = []
    for ci, nb in enumerate(cands):
        blocked = S[CENTRAL] | S[nb]
        for tid in range(len(TRIPLES)):
            if tid in forbidden: continue
            if any(e in blocked for e in TRI_EDGES[tid]): continue
            x_index[(ci, tid)] = len(xs); xs.append((ci, tid))
    nx = len(xs); ny = len(cands); nvar = nx + ny
    rows, cols, data, rhs = [], [], [], []
    def add_eq(terms, b):
        r = len(rhs); rhs.append(b)
        for c, v in terms:
            rows.append(r); cols.append(c); data.append(v)
    add_eq([(nx + ci, 1.0) for ci in range(ny)], 3.0)
    by_c_orbit = {}
    by_c_edge = {}
    by_triple = {}
    for xi, (ci, tid) in enumerate(xs):
        by_c_orbit.setdefault((ci, TRI_ORBIT[tid]), []).append(xi)
        by_triple.setdefault(tid, []).append(xi)
        for e in TRI_EDGES[tid]:
            by_c_edge.setdefault((ci, EIDX[e]), []).append(xi)
    for ci, nb in enumerate(cands):
        blocked = S[CENTRAL] | S[nb]
        for o in range(40):
            add_eq([(xi, 1.0) for xi in by_c_orbit.get((ci, o), [])] +
                   [(nx + ci, -1.0)], 0.0)
        for e in ALL_EDGES:
            if e in blocked: continue
            add_eq([(xi, 1.0) for xi in by_c_edge.get((ci, EIDX[e]), [])] +
                   [(nx + ci, -1.0)], 0.0)
    Aeq = sparse.csr_matrix((data, (rows, cols)), shape=(len(rhs), nvar))
    rows, cols, data, ub = [], [], [], []
    def add_ub(terms, b):
        r = len(ub); ub.append(b)
        for c, v in terms:
            rows.append(r); cols.append(c); data.append(v)
    for tid, xis in by_triple.items():
        add_ub([(xi, 1.0) for xi in xis], 1.0)
    for e in ALL_EDGES:
        if e in S[CENTRAL]: continue
        add_ub([(nx + ci, 1.0) for ci, nb in enumerate(cands) if e in S[nb]], 1.0)
    Aub = sparse.csr_matrix((data, (rows, cols)), shape=(len(ub), nvar))
    res = linprog(c=np.zeros(nvar), A_ub=Aub, b_ub=np.array(ub),
                  A_eq=Aeq, b_eq=np.array(rhs),
                  bounds=[(0, None)] * nx + [(0, 1)] * ny,
                  method="highs", options={"time_limit": 120.0})
    out = {"case": name, "kept": kept_nbs, "candidates": ny, "x_vars": nx,
           "eq": len(rhs), "ub": len(ub), "status": int(res.status),
           "message": str(res.message), "wall_s": round(time.time() - t0, 2)}
    if res.status == 0:
        y = res.x[nx:]
        out["y_positive"] = int((y > 1e-6).sum())
        out["y_max"] = float(y.max())
        out["y_top"] = [[int(cands[i]), round(float(y[i]), 4)]
                        for i in np.argsort(-y)[:8]]
    print(json.dumps(out), flush=True)
    return out

if __name__ == "__main__":
    cases = []
    for idx in range(5):
        kept, forb = setup(idx)
        cases.append((f"sample{idx}", kept, forb))
    # positive control: original cfg3 first three neighbours/tables, completion known
    kept_pos = neigh[:3]
    forb_pos = set().union(*[set(t) for t in tables[:3]])
    check_config(kept_pos, tables[:3])
    cases.append(("positive_cfg3", kept_pos, forb_pos))
    t0 = time.time()
    with Pool(3) as pool:
        results = pool.map(solve_case, cases)
    summary = {"results": results, "runtime_s": round(time.time() - t0, 2)}
    (HERE / "audit_20261222_1457.json").write_text(json.dumps(summary, indent=1))
    print("SUMMARY", [(r["case"], r["status"], r["wall_s"]) for r in results],
          "runtime", summary["runtime_s"], flush=True)
