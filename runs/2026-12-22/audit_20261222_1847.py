#!/usr/bin/env python3
"""18:47 run: GLOBAL coupled MILP filter test (distinct from per-candidate MILP
discarded 15:07 and from LP relaxations). One MILP chooses all 3 new neighbours
(y[s,c]) and all 3 tables (x[s,t]) at once:
  sum_c y[s,c]=1;  sum_{t in orbit o} x[s,t]=1;
  per slot s, edge e not in central: sum_{t ni e} x[s,t] + sum_{c ni e} y[s,c] = 1
    (triple covers e iff neighbour does not; x restricted to triples with no
     central edge, candidates disjoint from central+kept);
  sum_s x[s,t]<=1 (tables disjoint); sum_s y[s,c]<=1;
  per edge e: sum_s sum_{c ni e} y[s,c]<=1 (new matchings pairwise disjoint).
Feasibility (objective 0), scipy/HiGHS, 100 s limit per case, 3 cases in parallel:
sample0 (closed exhaustively, no completion), sample12 (closed, no completion),
positive control (kept = first 3 cfg3 neighbours/tables, completion = other 3,
solution vector asserted against every constraint before solving).
A timeout proves nothing; filter only counts if it proves closed cases infeasible
fast while keeping the positive control feasible."""
import json, time
from collections import Counter
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

HERE = Path(__file__).resolve().parent
T0 = time.time(); P = 17; CENTRAL = 1121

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

CENTRAL_EDGES = S[CENTRAL]
EDGES = sorted(ALL_EDGES - CENTRAL_EDGES)          # 128 edges
EIDX = {e: i for i, e in enumerate(EDGES)}

def build(kept_nbs, forbidden):
    cands = candidates_for(kept_nbs)
    # triples usable in a new table: not forbidden, no central edge
    tris = [t for t in range(len(TRIPLES)) if t not in forbidden
            and not any(e in CENTRAL_EDGES for e in TRI_EDGES[t])]
    nt, nc = len(tris), len(cands)
    # var layout: x[s*nt+i], y[3*nt + s*nc+j]
    nvar = 3 * nt + 3 * nc
    rows, lb, ub = [], [], []
    def add(coefs, lo, hi):
        rows.append(coefs); lb.append(lo); ub.append(hi)
    for s in range(3):
        add([(3 * nt + s * nc + j, 1) for j in range(nc)], 1, 1)          # one neighbour
        for o in range(40):                                                # orbit transversal
            add([(s * nt + i, 1) for i, t in enumerate(tris)
                 if TRI_ORBIT[t] == o], 1, 1)
        for e in EDGES:                                                    # edge covered xor neighbour
            co = [(s * nt + i, 1) for i, t in enumerate(tris) if e in TRI_EDGES[t]]
            co += [(3 * nt + s * nc + j, 1) for j, c in enumerate(cands)
                   if e in S[c]]
            add(co, 1, 1)
    for i in range(nt):                                                    # tables disjoint
        add([(s * nt + i, 1) for s in range(3)], 0, 1)
    for j in range(nc):                                                    # neighbour used once
        add([(3 * nt + s * nc + j, 1) for s in range(3)], 0, 1)
    for e in EDGES:                                                        # matchings disjoint
        add([(3 * nt + s * nc + j, 1) for s in range(3)
             for j, c in enumerate(cands) if e in S[c]], 0, 1)
    A = lil_matrix((len(rows), nvar), dtype=float)
    for r, co in enumerate(rows):
        for v, w in co:
            A[r, v] = w
    return cands, tris, A.tocsr(), np.array(lb, float), np.array(ub, float), nvar

def solve_case(args):
    name, kept_nbs, forbidden, known = args
    t0 = time.time()
    cands, tris, A, lb, ub, nvar = build(kept_nbs, forbidden)
    nt, nc = len(tris), len(cands)
    info = {"case": name, "kept": kept_nbs, "candidates": nc,
            "triples": nt, "vars": nvar, "constraints": int(A.shape[0]),
            "nnz": int(A.nnz)}
    if known is not None:  # assert known completion satisfies every constraint
        sol = np.zeros(nvar)
        for s, (nb, tb) in enumerate(known):
            sol[3 * nt + s * nc + cands.index(nb)] = 1
            for t in tb:
                sol[s * nt + tris.index(t)] = 1
        vals = A @ sol
        assert np.all(vals >= lb - 1e-9) and np.all(vals <= ub + 1e-9), \
            (vals - lb).min()
        info["known_solution_verified"] = True
    res = milp(c=np.zeros(nvar), integrality=np.ones(nvar),
               bounds=Bounds(0, 1),
               constraints=LinearConstraint(A, lb, ub),
               options={"time_limit": 100.0, "disp": False,
                        "mip_rel_gap": 0.0})
    info.update({"status": int(res.status), "message": str(res.message),
                 "success": bool(res.success),
                 "has_solution": res.x is not None,
                 "wall_s": round(time.time() - t0, 2)})
    if res.x is not None:  # verify any returned solution from definitions
        x = np.rint(res.x).astype(int)
        assert np.all(np.abs(res.x - x) < 1e-6)
        vals = A @ x
        assert np.all(vals >= lb - 1e-9) and np.all(vals <= ub + 1e-9)
        got = []
        for s in range(3):
            nb = cands[int(np.argmax(x[3 * nt + s * nc:3 * nt + (s + 1) * nc]))]
            tb = [tris[i] for i in range(nt) if x[s * nt + i]]
            got.append((nb, tb))
        check_config(kept_nbs + [g[0] for g in got],
                     [list(t) for t in
                      [tables[neigh.index(k)] if k in neigh else None
                       for k in kept_nbs]] if False else
                     _kept_tables[name] + [g[1] for g in got])
        info["solution_neighbours"] = [g[0] for g in got]
        info["solution_verified"] = True
    print(name, json.dumps(info), flush=True)
    return info

_kept_tables = {}
def main():
    cases = []
    for idx in (0, 12):
        kept, forb = setup(idx)
        (k, alt), ov = sample[idx]
        kept_idx = [k] + [i for i, v in ov.items() if v == 0]
        _kept_tables[f"sample{idx}"] = [list(alt)] + [tables[i] for i in kept_idx[1:]]
        cases.append((f"sample{idx}", kept, forb, None))
    kept_pos = neigh[:3]
    _kept_tables["positive"] = tables[:3]
    forb_pos = set().union(*[set(t) for t in tables[:3]])
    known = list(zip(neigh[3:], tables[3:]))
    cases.append(("positive", kept_pos, forb_pos, known))
    with Pool(3) as pool:
        results = pool.map(solve_case, cases)
    out = {"results": results, "runtime_s": round(time.time() - T0, 2)}
    (HERE / "audit_20261222_1847.json").write_text(json.dumps(out, indent=1))
    print("DONE", out["runtime_s"], flush=True)

if __name__ == "__main__":
    main()
