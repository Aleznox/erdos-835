#!/usr/bin/env python3
"""LP filter + valid packing/clique cuts (next step from 14:57 basic LP).

Basic LP (audit_20261222_1457.py) was feasible on samples 0-3 (closed, no
completion), sample 4 (partial) and positive control cfg3, so it does not
filter. This run adds valid cuts of a different nature: packing bounds for
triples inside a small vertex set V. In one real table the triples are
pairwise edge-disjoint, so the number of table triples contained in V is at
most alpha(|V|): |V|=4 -> 1 (any two triples in a 4-set share an edge),
|V|=5 -> 2, |V|=6 -> 4 (vertex-degree count). Hence, with 3 tables to find,
  aggregate:  sum_c sum_{t subset V} x[c,t] <= 3*alpha   (mode agg4/agg5)
  per cand.:  sum_{t subset V} x[c,t]     <= alpha*y[c]  (mode perc4)
These are not implied by the basic LP (edge counting only gives
sum_{t subset V} x[c,t] <= C(|V|,2)/3 * y[c], i.e. 2, 10/3, 5 for |V|=4,5,6;
triple-disjointness only gives aggregate <= C(|V|,3)).
Any true completion satisfies them, so infeasibility soundly discards an
alternative; the positive control must stay feasible.
Diagnostics on a feasible point: max aggregate lhs for |V|=4,5,6 and max
per-candidate |V|=4 violation, to see which stronger family would cut it.
"""
import importlib.util, json, sys, time
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy import sparse

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "base1457", HERE / "audit_20261222_1457.py")
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
S, TRIPLES, ALL_EDGES, EIDX = B.S, B.TRIPLES, B.ALL_EDGES, B.EIDX
TRI_EDGES, TRI_ORBIT, CENTRAL = B.TRI_EDGES, B.TRI_ORBIT, B.CENTRAL
TIDX = {t: i for i, t in enumerate(TRIPLES)}
ALPHA = {4: 1, 5: 2, 6: 4}
VGROUPS = {k: [[TIDX[t] for t in combinations(V, 3)]
               for V in combinations(range(17), k)] for k in (4, 5, 6)}

def solve_case(args):
    mode, name, kept_nbs, forbidden = args
    t0 = time.time()
    cands = B.candidates_for(kept_nbs)
    x_index, xs = {}, []
    for ci, nb in enumerate(cands):
        blocked = S[CENTRAL] | S[nb]
        for tid in range(len(TRIPLES)):
            if tid in forbidden: continue
            if any(e in blocked for e in TRI_EDGES[tid]): continue
            x_index[(ci, tid)] = len(xs); xs.append((ci, tid))
    nx, ny = len(xs), len(cands); nvar = nx + ny
    rows, cols, data, rhs = [], [], [], []
    def add_eq(terms, b):
        r = len(rhs); rhs.append(b)
        for c, v in terms:
            rows.append(r); cols.append(c); data.append(v)
    add_eq([(nx + ci, 1.0) for ci in range(ny)], 3.0)
    by_c_orbit, by_c_edge, by_triple = {}, {}, {}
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
    n_base_ub = len(ub)
    if mode in ("agg4", "agg5"):
        k = int(mode[-1])
        for tids in VGROUPS[k]:
            terms = [(xi, 1.0) for tid in tids
                     for xi in by_triple.get(tid, [])]
            if terms:
                add_ub(terms, 3.0 * ALPHA[k])
    elif mode == "perc4":
        for ci in range(ny):
            for tids in VGROUPS[4]:
                terms = [(x_index[(ci, tid)], 1.0) for tid in tids
                         if (ci, tid) in x_index]
                if len(terms) >= 2:  # 0/1-term rows implied by orbit eq
                    add_ub(terms + [(nx + ci, -1.0)], 0.0)
    else:
        raise ValueError(mode)
    Aub = sparse.csr_matrix((data, (rows, cols)), shape=(len(ub), nvar))
    build_s = time.time() - t0
    res = linprog(c=np.zeros(nvar), A_ub=Aub, b_ub=np.array(ub),
                  A_eq=Aeq, b_eq=np.array(rhs),
                  bounds=[(0, None)] * nx + [(0, 1)] * ny,
                  method="highs", options={"time_limit": 240.0})
    out = {"mode": mode, "case": name, "kept": kept_nbs, "candidates": ny,
           "x_vars": nx, "eq": len(rhs), "ub_base": n_base_ub,
           "ub_total": len(ub), "ub_nnz": int(Aub.nnz),
           "status": int(res.status), "message": str(res.message),
           "build_s": round(build_s, 2),
           "wall_s": round(time.time() - t0, 2)}
    if res.status == 0:
        x, y = res.x[:nx], res.x[nx:]
        out["y_positive"] = int((y > 1e-6).sum())
        out["y_top"] = [[int(cands[i]), round(float(y[i]), 4)]
                        for i in np.argsort(-y)[:8]]
        # diagnostics: aggregate lhs per |V|, per-candidate |V|=4 violation
        s_t = np.zeros(len(TRIPLES))
        np.add.at(s_t, [tid for _, tid in xs], x)
        for k in (4, 5, 6):
            lhs = np.array([s_t[tids].sum() for tids in VGROUPS[k]])
            out[f"agg{k}_max_lhs"] = round(float(lhs.max()), 4)
            out[f"agg{k}_bound"] = 3 * ALPHA[k]
        X = np.zeros((len(TRIPLES), ny))
        X[[tid for _, tid in xs], [ci for ci, _ in xs]] = x
        inc4 = np.zeros((len(VGROUPS[4]), len(TRIPLES)))
        for r, tids in enumerate(VGROUPS[4]):
            inc4[r, tids] = 1.0
        viol = inc4 @ X - y[None, :]
        out["perc4_max_violation"] = round(float(viol.max()), 4)
    print(json.dumps(out), flush=True)
    return out

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "agg4"
    wanted = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    cases = []
    for idx in range(5):
        kept, forb = B.setup(idx)
        cases.append((mode, f"sample{idx}", kept, forb))
    kept_pos = B.neigh[:3]
    forb_pos = set().union(*[set(t) for t in B.tables[:3]])
    B.check_config(kept_pos, B.tables[:3])
    cases.append((mode, "positive_cfg3", kept_pos, forb_pos))
    if wanted:
        cases = [c for c in cases if c[1] in wanted]
    t0 = time.time()
    with Pool(min(3, len(cases))) as pool:
        results = pool.map(solve_case, cases)
    summary = {"mode": mode, "results": results,
               "runtime_s": round(time.time() - t0, 2)}
    tag = mode if not wanted else mode + "_" + "-".join(wanted)
    (HERE / f"audit_20261222_1527_{tag}.json").write_text(
        json.dumps(summary, indent=1))
    print("SUMMARY", mode,
          [(r["case"], r["status"], r["wall_s"]) for r in results],
          "runtime", summary["runtime_s"], flush=True)
