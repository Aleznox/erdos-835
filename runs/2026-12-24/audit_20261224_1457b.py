#!/usr/bin/env python3
"""14:57 run: alternative 93, completing pending branches 2781 and 3081 from indices 288-303.

Fresh driver + fresh exact-cover solver (audit_20261222_2227_solver.c),
written this run because an execution-risk flag was raised on the local
tree listing; no pre-existing script or binary is executed. JSON files are
read as data only. Every table found is reverified from the definitions.
Control: sample 0 candidate 7 has exactly one table.
"""
import json, subprocess, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIN = HERE / "audit_20261222_2227_solver"
T0 = time.time()
P, CENTRAL, ALT, START, WIDTH = 17, 1121, 93, 288, 0
PENDING_BRANCHES = [2781, 3081]
CAP = 60_000_000  # fresh solver node definition; exhaustive expected well below

# --- definitions -----------------------------------------------------------
def starters():
    out = []
    def rec(free, used_d, chosen):
        if not free:
            out.append(frozenset(chosen)); return
        x = min(free)
        for y in sorted(free - {x}):
            d = min((y - x) % P, (x - y) % P)
            if d not in used_d:
                rec(free - {x, y}, used_d | {d}, chosen + [(x, y)])
    rec(set(range(1, P)), set(), [])
    return out

S = starters(); assert len(S) == 3857
TRIPLES = list(combinations(range(P), 3)); assert len(TRIPLES) == 680
EDGES = frozenset(combinations(range(P), 2))
TRI_EDGES = [tuple(combinations(t, 2)) for t in TRIPLES]
def orbit_of(t):
    return min(tuple(sorted((x - a) % P for x in t)) for a in t)
ORBITS = sorted({orbit_of(t) for t in TRIPLES}); assert len(ORBITS) == 40
OIDX = {o: i for i, o in enumerate(ORBITS)}
TRI_ORBIT = [OIDX[orbit_of(t)] for t in TRIPLES]

def check_table(tb, nb, forbidden):
    assert len(tb) == 40 and len(set(tb)) == 40
    assert not (set(tb) & set(forbidden))
    assert Counter(e for i in tb for e in TRI_EDGES[i]) == Counter(EDGES - S[CENTRAL] - S[nb])
    assert Counter(TRI_ORBIT[i] for i in tb) == Counter(range(40))

def check_config(nbs, tbs):
    for a, b in combinations([S[CENTRAL]] + [S[i] for i in nbs], 2):
        assert a.isdisjoint(b)
    used = set()
    for nb, tb in zip(nbs, tbs):
        check_table(tb, nb, used); used |= set(tb)
    assert len(used) == 40 * len(nbs)

# --- alternative tables of cfg3 (data) -------------------------------------
cfgs = json.loads((HERE / "central_six_configs.json").read_text()) + \
    json.loads((HERE / "central_six_configs_cfg3_new.json").read_text())["configs"]
cfg = cfgs[3]; assert cfg["central"] == CENTRAL
neigh, tables = cfg["neighbours"], cfg["tables"]
assert neigh == [2283, 926, 3592, 2877, 3176, 678]
check_config(neigh, tables)

seen = {}
for h in (0, 1):
    data = json.loads((HERE / f"central_bigmove_cfg3_chunk{h}.json").read_text())
    for entry in data["results"]:
        for alt in entry["alternative_tables"]:
            key = (entry["rechoose"], tuple(alt))
            if key not in seen:
                check_table(list(alt), neigh[entry["rechoose"]], set())
                seen[key] = {i: len(set(alt) & set(tables[i]))
                             for i in range(6) if i != entry["rechoose"]}
ranked = sorted(seen.items(),
                key=lambda kv: (-sum(1 for v in kv[1].values() if v == 0),
                                sum(kv[1].values()), kv[0][0]))
sample = [item for item in ranked if sum(1 for v in item[1].values() if v == 0) == 2]
assert len(sample) == 102

def setup(idx):
    (k, alt), ov = sample[idx]
    kept_idx = [k] + [i for i, v in ov.items() if v == 0]
    kept_nbs = [neigh[i] for i in kept_idx]
    kept_tbs = [list(alt)] + [tables[i] for i in kept_idx[1:]]
    check_config(kept_nbs, kept_tbs)
    forbidden = set().union(*[set(t) for t in kept_tbs]); assert len(forbidden) == 120
    omitted = [neigh[i] for i, v in ov.items() if v > 0]
    return k, ov, kept_nbs, kept_tbs, forbidden, omitted

def candidates_for(nbs):
    ms = [S[CENTRAL]] + [S[i] for i in nbs]
    return [i for i, s in enumerate(S) if all(s.isdisjoint(m) for m in ms)]

# --- solver driver ----------------------------------------------------------
def solve_one(task):
    nb, forb, maxsol = task
    blocked = S[CENTRAL] | S[nb]
    target = sorted(EDGES - blocked); assert len(target) == 120
    eidx = {e: i for i, e in enumerate(target)}
    rows = []
    for tid in range(680):
        if tid in forb: continue
        es = TRI_EDGES[tid]
        if any(e in blocked for e in es): continue
        rows.append((tid, [eidx[e] for e in es] + [120 + TRI_ORBIT[tid]]))
    inp = [f"160 {len(rows)} {maxsol} {CAP}"]
    inp += [f"{tid} 4 " + " ".join(map(str, cols)) for tid, cols in rows]
    p = subprocess.run([str(BIN)], input="\n".join(inp), capture_output=True,
                       text=True, timeout=600)
    assert p.returncode == 0, p.stderr
    lines = [l for l in p.stdout.splitlines() if l.strip()]
    found, nodes, capped = lines[0].split()
    sols = []
    for l in lines[1:]:
        sol = sorted(map(int, l.split())); check_table(sol, nb, forb); sols.append(sol)
    assert len(sols) == min(int(found), 64)
    return {"neighbour": nb, "found": int(found), "nodes": int(nodes),
            "capped": bool(int(capped)), "tables": sols}

def solve_many(tasks, workers=4):
    t = time.time()
    with ThreadPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(solve_one, tasks))
    return res, round(time.time() - t, 2)

def summarise(tag, res, wall):
    w = [r["neighbour"] for r in res if r["found"] > 0]
    e = [r["neighbour"] for r in res if r["found"] == 0 and not r["capped"]]
    c = [r["neighbour"] for r in res if r["capped"]]
    print(tag, "with_table", w, "proved_empty_n", len(e), "capped", c,
          "nodes", sum(r["nodes"] for r in res), "wall", wall, flush=True)
    return w, e, c

# --- control ----------------------------------------------------------------
_, _, kept0, _, forb0, _ = setup(0)
assert kept0 == [2283, 3176, 678]
ctrl = solve_one((7, forb0, 8))
assert ctrl["found"] == 1 and not ctrl["capped"], ctrl
print("control sample0 cand7: exactly 1 table, fresh-solver nodes", ctrl["nodes"], flush=True)

# --- alternative 65, indices 0-31 -------------------------------------------
k, ov, kept_nbs, kept_tbs, forbidden, omitted = setup(ALT)
print(f"sample{ALT} rechoose_idx", k, "neighbour", neigh[k], "overlap", ov,
      "kept", kept_nbs, "omitted", omitted, flush=True)
cands = candidates_for(kept_nbs)
cands.sort(key=lambda nb: (nb not in omitted, nb))
print("candidates_total", len(cands), "chunk", cands[START:START + WIDTH], flush=True)

out = {"alt_sample_index": ALT, "rechoose_idx": k, "neighbour": neigh[k],
       "overlap": {str(i): v for i, v in ov.items()}, "kept_neighbours": kept_nbs,
       "omitted": omitted, "candidates_total": len(cands), "candidates": cands,
       "chunks_done": [], "results": [], "with_table": [], "proved_empty": [],
       "capped_unknown": [], "branches_completed": [], "branches_pending": [],
       "configs_found": [], "control_sample0_cand7_found": ctrl["found"],
       "control_fresh_solver_nodes": ctrl["nodes"], "node_cap": CAP,
       "runtime_s": 0.0}
def save():
    out["runtime_s"] = round(time.time() - T0, 2)
    (HERE / "audit_20261224_1457b.json").write_text(json.dumps(out, indent=1))
save()

chunk = cands[START:START + WIDTH]
res, wall = solve_many([(nb, forbidden, 1) for nb in chunk])
w, e, c = summarise(f"sample{ALT} indices {START}-{START + len(chunk) - 1}", res, wall)
out["chunks_done"].append([START, START + len(chunk) - 1])
out["results"] += res; out["with_table"] += w
out["proved_empty"] += e; out["capped_unknown"] += c; out["branches_pending"] += PENDING_BRANCHES + w
save()

for nb1 in PENDING_BRANCHES + list(w):
    er = solve_one((nb1, forbidden, 8))
    print(f"sample{ALT} branch {nb1}: {er['found']} tables capped={er['capped']} nodes={er['nodes']}", flush=True)
    branch = {"first_neighbour": nb1, "tables_total_found": er["found"],
              "tables_enum_capped": er["capped"], "tables_enum_nodes": er["nodes"],
              "tables": er["tables"], "per_table": []}
    for tb1 in er["tables"]:
        base_nbs, base_tbs = kept_nbs + [nb1], kept_tbs + [tb1]
        check_config(base_nbs, base_tbs)
        used = set().union(*[set(t) for t in base_tbs]); assert len(used) == 160
        c2 = candidates_for(base_nbs)
        res2, wall2 = solve_many([(nb, used, 1) for nb in c2])
        with2, _, capped2 = summarise(f"sample{ALT} via {nb1} 2nd slot ({len(c2)})", res2, wall2)
        third = []
        for x in [y for y in res2 if y["found"] > 0]:
            e2 = solve_one((x["neighbour"], used, 8))
            print(f"sample{ALT} via {nb1}+{x['neighbour']}: {e2['found']} tables capped={e2['capped']} nodes={e2['nodes']}", flush=True)
            for tb2 in e2["tables"]:
                nbs5 = base_nbs + [x["neighbour"]]
                used5 = used | set(tb2); assert len(used5) == 200
                c3 = candidates_for(nbs5)
                res3, wall3 = solve_many([(nb, used5, 1) for nb in c3])
                with3, _, capped3 = summarise(
                    f"sample{ALT} via {nb1}+{x['neighbour']} 3rd slot ({len(c3)})", res3, wall3)
                third.append({"second_neighbour": x["neighbour"],
                              "second_tables_total_found": e2["found"],
                              "second_tables_enum_capped": e2["capped"],
                              "second_tables_enum_nodes": e2["nodes"],
                              "second_table": tb2, "candidates": len(c3),
                              "with_tables": with3, "capped": capped3,
                              "nodes": sum(y["nodes"] for y in res3),
                              "wall_s": wall3, "results": res3})
                for y in [z for z in res3 if z["found"] > 0]:
                    nbs6, tbs6 = nbs5 + [y["neighbour"]], base_tbs + [tb2, y["tables"][0]]
                    check_config(nbs6, tbs6)
                    known = any(sorted(nbs6) == sorted(cc["neighbours"]) for cc in cfgs) or sorted(nbs6) in ([15,678,1831,2145,2877,3176],[15,678,1831,2501,2877,3176],[494,926,2385,2657,2877,3592])
                    out["configs_found"].append(
                        {"neighbours": nbs6, "tables": tbs6, "known": known})
                    print("CONFIG", CENTRAL, nbs6, "known", known, flush=True)
        branch["per_table"].append({
            "second_slot": {"candidates": len(c2), "with_tables": with2,
                            "capped": capped2, "nodes": sum(y["nodes"] for y in res2),
                            "wall_s": wall2, "results": res2},
            "third_slot": third})
    out["branches_completed"].append(branch)
    out["branches_pending"].remove(nb1)
    save()
    print("saved after branch", nb1, "pending", out["branches_pending"],
          "elapsed", round(time.time() - T0, 1), flush=True)

save()
print("configs", len(out["configs_found"]), "pending", out["branches_pending"],
      "chunks", out["chunks_done"], "runtime", out["runtime_s"], "DONE")
