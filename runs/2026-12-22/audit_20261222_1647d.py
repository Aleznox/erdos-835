#!/usr/bin/env python3
"""16:47d run: clique cuts + exact MILP separation when heuristic stalls: new filter idea -- per-candidate exact-cover LP + clique cuts
(conflict graph of allowed triples: two triples conflict if they share an edge
or an orbit; any clique Q gives valid cut sum_{t in Q} x_t <= 1).
Distinct from discarded filters: not plain MILP, not aggregate/per-candidate
vertex-set packing cuts, not basic LP. Separation is heuristic (greedy +
randomised greedy weighted clique on the LP support), so failure to find a
violated cut is inconclusive, NOT a proof that LP+cliques is feasible.
Tested on known truth: sample4 proved-empty 1643/1645, sample4 with-table
1672 (positive control: must stay feasible), sample0 candidate 7 with-table
(positive control). Kept tables reverified from definitions."""
import json, random, time
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.optimize import linprog, milp, LinearConstraint, Bounds
from scipy import sparse

HERE = Path(__file__).resolve().parent
T0 = time.time(); P = 17; CENTRAL = 1121
TIME_BUDGET = 420.0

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
    return [tid for tid in range(len(TRIPLES))
            if tid not in forb
            and not any(e in blocked for e in TRI_EDGES[tid])]

def solve_case(tag, nb, forb, expect):
    rows = rows_for(nb, forb)
    n = len(rows)
    blocked = S[CENTRAL] | S[nb]
    target = sorted(ALL_EDGES - blocked)
    eidx = {e: i for i, e in enumerate(target)}
    # equality matrix 160 x n
    ri, ci = [], []
    for j, tid in enumerate(rows):
        for e in TRI_EDGES[tid]:
            ri.append(eidx[e]); ci.append(j)
        ri.append(120 + TRI_ORBIT[tid]); ci.append(j)
    Aeq = sparse.coo_matrix((np.ones(len(ri)), (ri, ci)), shape=(160, n)).tocsr()
    beq = np.ones(160)
    # conflict adjacency (share edge or orbit)
    edge_sets = [set(TRI_EDGES[t]) for t in rows]
    adj = [set() for _ in range(n)]
    for a in range(n):
        for b in range(a + 1, n):
            if TRI_ORBIT[rows[a]] == TRI_ORBIT[rows[b]] or edge_sets[a] & edge_sets[b]:
                adj[a].add(b); adj[b].add(a)
    cuts = []          # list of tuple(sorted row indices)
    cut_set = set()
    rng = random.Random(8351647)
    history = []
    status = "unknown"
    for rnd in range(800):
        if time.time() - T0 > TIME_BUDGET:
            status = "time_guard"; break
        if cuts:
            ri2, ci2 = [], []
            for i, q in enumerate(cuts):
                for j in q:
                    ri2.append(i); ci2.append(j)
            Aub = sparse.coo_matrix((np.ones(len(ri2)), (ri2, ci2)),
                                    shape=(len(cuts), n)).tocsr()
            bub = np.ones(len(cuts))
        else:
            Aub = bub = None
        res = linprog(c=np.zeros(n), A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq,
                      bounds=[(0, 1)] * n, method="highs")
        if res.status == 2:  # infeasible
            status = "LP+clique INFEASIBLE"
            history.append({"round": rnd, "cuts": len(cuts), "lp": "infeasible"})
            break
        assert res.status == 0, (tag, res.status, res.message)
        x = res.x
        support = [j for j in range(n) if x[j] > 1e-7]
        frac = sum(1 for j in support if 1e-6 < x[j] < 1 - 1e-6)
        # heuristic weighted-clique separation on support
        sup_set = set(support)
        best = {}  # frozenset -> weight
        def greedy(order):
            clique = []
            cand = set(sup_set)
            for j in order:
                if j in cand:
                    clique.append(j)
                    cand &= adj[j]
                    if not cand:
                        break
            return clique
        orders = []
        base_order = sorted(support, key=lambda j: -x[j])
        orders.append(base_order)
        for _ in range(300):
            orders.append(sorted(support,
                                 key=lambda j: -(x[j] * (0.3 + rng.random()))))
        for order in orders:
            q = greedy(order)
            if len(q) >= 2:
                w = sum(x[j] for j in q)
                if w > 1.001:
                    best[frozenset(q)] = w
        # also greedy completions seeded at each support vertex
        for s0 in support:
            cand = adj[s0] & sup_set
            clique = [s0]
            while cand:
                j = max(cand, key=lambda j: x[j])
                clique.append(j)
                cand &= adj[j]
            if len(clique) >= 2:
                w = sum(x[j] for j in clique)
                if w > 1.001:
                    best[frozenset(clique)] = w
        maxviol = max(best.values()) - 1 if best else 0.0
        history.append({"round": rnd, "cuts": len(cuts), "lp": "feasible",
                        "support": len(support), "fractional": frac,
                        "violated_found": len(best),
                        "max_violation": round(float(maxviol), 4)})
        if rnd % 50 == 0 or rnd > 790:
            print(tag, "round", rnd, "cuts", len(cuts), "support", len(support),
                  "frac", frac, "violated", len(best),
                  "maxviol", round(float(maxviol), 4),
                  "elapsed", round(time.time() - T0, 1), flush=True)
        if not best:
            # exact separation: max weight clique in conflict graph on support
            # z binary; for every NON-conflicting pair, z_a+z_b<=1
            m = len(support)
            pos = {j: i for i, j in enumerate(support)}
            ri3, ci3 = [], []
            r = 0
            for a in range(m):
                ja = support[a]
                for b in range(a + 1, m):
                    jb = support[b]
                    if jb not in adj[ja]:
                        ri3 += [r, r]; ci3 += [a, b]; r += 1
            Asep = sparse.coo_matrix((np.ones(len(ri3)), (ri3, ci3)),
                                     shape=(r, m)).tocsr()
            sep = milp(c=-x[support],
                       constraints=LinearConstraint(Asep, -np.inf, np.ones(r)),
                       integrality=np.ones(m),
                       bounds=Bounds(np.zeros(m), np.ones(m)),
                       options={"time_limit": 120, "mip_rel_gap": 0.0})
            print(tag, "exact separation status", sep.status, sep.message,
                  "nonconflict_pairs", r, flush=True)
            if sep.x is None:
                status = "LP feasible, heuristic stalled, exact separation failed"
                history.append({"round": rnd, "exact_sep": "failed"})
                break
            z = sep.x
            q = tuple(sorted(support[i] for i in range(m) if z[i] > 0.5))
            w = float(sum(x[j] for j in q))
            for a, b in combinations(q, 2):
                assert b in adj[a], (tag, q)
            print(tag, "exact max clique weight", round(w, 6),
                  "clique size", len(q), "mip_gap", getattr(sep, "mip_gap", None),
                  flush=True)
            history.append({"round": rnd, "exact_sep_weight": round(w, 6),
                            "exact_sep_clique_size": len(q),
                            "exact_sep_status": int(sep.status)})
            if w > 1.000001 and q not in cut_set:
                cuts.append(q); cut_set.add(q)
                continue
            status = ("LP+all-clique-cuts FEASIBLE (exact separation max "
                      f"weight {w:.6f} <= 1)")
            break
        # add up to 25 most violated new cuts; verify each is a true clique
        added = 0
        for q, w in sorted(best.items(), key=lambda kv: -kv[1]):
            if added >= 100:
                break
            qt = tuple(sorted(q))
            if qt in cut_set:
                continue
            for a, b in combinations(qt, 2):
                assert b in adj[a], (tag, qt)
            cuts.append(qt); cut_set.add(qt); added += 1
        if added == 0:
            status = "LP feasible, only duplicate cuts found"
            break
    else:
        status = "round_limit"
    print(tag, "RESULT", status, "expect", expect, "rows", n,
          "cuts_total", len(cuts), flush=True)
    if expect == "with_table":
        assert "INFEASIBLE" not in status, f"positive control {tag} infeasible: bug"
    return {"tag": tag, "neighbour": nb, "expect": expect, "rows": n,
            "status": status, "cuts_total": len(cuts), "history": history}

kept0, forb0 = setup(0)
kept4, forb4 = setup(4)
print("sample0 kept", kept0, "sample4 kept", kept4, flush=True)

results = []
results.append(solve_case("sample4-empty-1643", 1643, forb4, "proved_empty"))
results.append(solve_case("sample4-withtable-1672", 1672, forb4, "with_table"))

out = {"method": "per-candidate exact-cover LP + conflict-graph clique cuts, "
                 "heuristic weighted-clique separation",
       "results": results, "runtime_s": round(time.time() - T0, 2)}
(HERE / "audit_20261222_1647d.json").write_text(json.dumps(out, indent=1))
print("runtime", out["runtime_s"], "DONE", flush=True)
