#!/usr/bin/env python3
"""11:07 run: retry final 14 capped of sample 2 at 20M; if closed, start sample 3 indices 0-31 cap5M and complete branches found first-slot candidates at nodecap 20M, own fresh DLX.
Control: sample 0 candidate 7 exactly 1 table. Branches completed exhaustively (2nd/3rd slots); capped = unknown.
Every table reverified from definitions."""
import json, subprocess, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIN = HERE / "audit_20261222_1107_dlx"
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
    omitted = [neigh[i] for i, v in ov.items() if v > 0]
    return k, ov, kept_nbs, kept_tbs, forbidden, omitted

k0, ov0, kept0, tbs0, forb0, omit0 = setup(0)
assert kept0 == [2283, 3176, 678]
k, ov, kept_nbs, kept_tbs, forbidden, omitted = setup(2)
print("sample2 rechoose_idx", k, "neighbour", neigh[k], "overlap", ov,
      "kept", kept_nbs, "omitted", omitted, flush=True)

def candidates_for(nbs):
    ms = [S[CENTRAL]] + [S[i] for i in nbs]
    return [i for i, s in enumerate(S) if all(s.isdisjoint(m) for m in ms)]

cands = candidates_for(kept_nbs)
cands.sort(key=lambda nb: (nb not in omitted, nb))
print("candidates_total", len(cands), "first32", cands[:32], flush=True)

def rows_for(nb, forb):
    blocked = S[CENTRAL] | S[nb]
    target = sorted(ALL_EDGES - blocked)
    eidx = {e: i for i, e in enumerate(target)}
    return [(tid, [eidx[e] for e in TRI_EDGES[tid]] + [120 + TRI_ORBIT[tid]])
            for tid in range(len(TRIPLES))
            if tid not in forb
            and not any(e in blocked for e in TRI_EDGES[tid])]

def run_batch(tasks, maxsol=1, nodecap=5_000_000):
    lines = [str(len(tasks))]
    for nb, forb in tasks:
        rows = rows_for(nb, forb)
        lines.append(f"160 {len(rows)} {maxsol} {nodecap}")
        lines += [f"{tid} 4 " + " ".join(map(str, c)) for tid, c in rows]
    p = subprocess.run([str(BIN)], input="\n".join(lines),
                       capture_output=True, text=True, timeout=900)
    assert p.returncode == 0, p.stderr
    out, pos, results = [l for l in p.stdout.splitlines() if l.strip()], 0, []
    for nb, forb in tasks:
        head = out[pos].split(); pos += 1
        assert head[0] == "RESULT"
        found, nodes, capped = int(head[1]), int(head[2]), bool(int(head[3]))
        sols = []
        for _ in range(min(found, 64)):
            sol = sorted(map(int, out[pos].split())); pos += 1
            check_table(sol, nb, forb); sols.append(sol)
        results.append({"neighbour": nb, "found": found, "nodes": nodes,
                        "capped": capped, "tables": sols})
    assert pos == len(out)
    return results

def run_parallel(tasks, maxsol=1, nodecap=5_000_000, workers=4):
    groups = [tasks[i::workers] for i in range(workers) if tasks[i::workers]]
    start = time.time()
    with ThreadPoolExecutor(max_workers=workers) as ex:
        parts = list(ex.map(lambda g: run_batch(g, maxsol, nodecap), groups))
    by = {r["neighbour"]: r for part in parts for r in part}
    return [by[nb] for nb, _ in tasks], round(time.time() - start, 2)

def summarise(tag, res, wall):
    w = [r["neighbour"] for r in res if r["found"] > 0]
    e = [r["neighbour"] for r in res if r["found"] == 0 and not r["capped"]]
    c = [r["neighbour"] for r in res if r["capped"]]
    print(tag, "with_table", w, "proved_empty_n", len(e), "capped", c,
          "nodes", sum(r["nodes"] for r in res), "wall", wall, flush=True)
    return w, e, c


def complete_branches(tag, kept_nbs_, kept_tbs_, forbidden_, first_list):
    branches, configs_all = [], []
    for nb1 in first_list:
        er = run_parallel([(nb1, forbidden_)], maxsol=8, nodecap=60_000_000)[0][0]
        print(f"{tag} branch {nb1}: {er['found']} tables capped={er['capped']} nodes={er['nodes']}", flush=True)
        branch = {"first_neighbour": nb1, "tables_total_found": er["found"],
                  "tables_enum_capped": er["capped"], "tables_enum_nodes": er["nodes"],
                  "tables": er["tables"], "per_table": []}
        for tb1 in er["tables"]:
            base_nbs, base_tbs = kept_nbs_ + [nb1], kept_tbs_ + [tb1]
            check_config(base_nbs, base_tbs)
            used = set().union(*[set(t) for t in base_tbs]); assert len(used) == 160
            c2 = candidates_for(base_nbs)
            res2, wall2 = run_parallel([(nb, used) for nb in c2])
            with2, _e, capped2 = summarise(f"{tag} via {nb1} 2nd slot ({len(c2)})", res2, wall2)
            third = []
            for x in [y for y in res2 if y["found"] > 0]:
                e2 = run_parallel([(x["neighbour"], used)], maxsol=8, nodecap=60_000_000)[0][0]
                print(f"{tag} via {nb1}+{x['neighbour']}: {e2['found']} tables capped={e2['capped']} nodes={e2['nodes']}", flush=True)
                for tb2 in e2["tables"]:
                    nbs5 = base_nbs + [x["neighbour"]]
                    used5 = used | set(tb2); assert len(used5) == 200
                    c3 = candidates_for(nbs5)
                    res3, wall3 = run_parallel([(nb, used5) for nb in c3])
                    with3, _e3, capped3 = summarise(f"{tag} via {nb1}+{x['neighbour']} 3rd slot ({len(c3)})", res3, wall3)
                    third.append({"second_neighbour": x["neighbour"],
                                  "second_tables_total_found": e2["found"],
                                  "second_tables_enum_capped": e2["capped"],
                                  "second_tables_enum_nodes": e2["nodes"],
                                  "second_table": tb2, "candidates": len(c3),
                                  "with_tables": with3, "capped": capped3,
                                  "nodes": sum(y["nodes"] for y in res3),
                                  "wall_s": wall3, "results": res3})
                    for y in [z for z in res3 if z["found"] > 0]:
                        nbs6 = nbs5 + [y["neighbour"]]
                        tbs6 = base_tbs + [tb2, y["tables"][0]]
                        check_config(nbs6, tbs6)
                        known = any(sorted(nbs6) == sorted(c["neighbours"]) for c in cfgs)
                        configs_all.append({"neighbours": nbs6, "tables": tbs6, "known": known})
                        print("CONFIG", CENTRAL, nbs6, "known", known, flush=True)
            branch["per_table"].append({
                "second_slot": {"candidates": len(c2), "with_tables": with2,
                                "capped": capped2, "nodes": sum(y["nodes"] for y in res2),
                                "wall_s": wall2, "results": res2},
                "third_slot": third})
        branches.append(branch)
    return branches, configs_all

ctrl, _ = run_parallel([(7, forb0)], maxsol=8, nodecap=60_000_000)
assert ctrl[0]["found"] == 1 and not ctrl[0]["capped"]
print("control sample0 cand7: 1 table, nodes", ctrl[0]["nodes"], flush=True)

chunk = [3176, 3183, 3200, 3210, 3253, 3268, 3337, 3605, 3626, 3651, 3657, 3696, 3707, 3712]
assert all(nb in cands for nb in chunk)
res, wall = run_parallel([(nb, forbidden) for nb in chunk], nodecap=20_000_000)
with_t, empty, capped = summarise("sample2 final capped-retry cap20M", res, wall)
branches2, configs2 = complete_branches("sample2", kept_nbs, kept_tbs, forbidden, with_t)
sample2_closed = (not capped) and (not with_t or all(
    not b["tables_enum_capped"] and all(
        not pt["second_slot"]["capped"] and all(not t["capped"] for t in pt["third_slot"])
        for pt in b["per_table"]) for b in branches2))
print("sample2_closed_after_retry", sample2_closed, flush=True)

sample3 = None
if sample2_closed and time.time() - T0 < 240:
    k3, ov3, kept3, tbs3, forb3, omit3 = setup(3)
    print("sample3 rechoose_idx", k3, "neighbour", neigh[k3], "overlap", ov3,
          "kept", kept3, "omitted", omit3, flush=True)
    cands3 = candidates_for(kept3)
    cands3.sort(key=lambda nb: (nb not in omit3, nb))
    print("sample3 candidates_total", len(cands3), "first32", cands3[:32], flush=True)
    chunk3 = cands3[:32]
    res3, wall3 = run_parallel([(nb, forb3) for nb in chunk3], nodecap=5_000_000)
    with3, empty3, capped3 = summarise("sample3 indices0-31 cap5M", res3, wall3)
    branches3, configs3 = complete_branches("sample3", kept3, tbs3, forb3, with3)
    sample3 = {"alt_sample_index": 3, "rechoose_idx": k3, "neighbour": neigh[k3],
               "overlap": {str(i): v for i, v in ov3.items()},
               "kept_neighbours": kept3, "omitted": omit3,
               "candidates_total": len(cands3), "candidates": cands3,
               "chunk_indices": [0, 31], "chunk": chunk3, "nodecap": 5_000_000,
               "results": res3, "with_table": with3, "proved_empty": empty3,
               "capped_unknown": capped3, "wall_s": wall3,
               "branches_completed": branches3, "configs_found": configs3}

out = {"alt_sample_index": 2, "rechoose_idx": k, "neighbour": neigh[k],
       "overlap": {str(i): v for i, v in ov.items()},
       "kept_neighbours": kept_nbs, "omitted": omitted,
       "candidates_total": len(cands), "candidates": cands,
       "chunk": chunk, "nodecap": 20_000_000, "capped_retry": True,
       "results": res, "with_table": with_t, "proved_empty": empty,
       "capped_unknown": capped, "wall_s": wall,
       "branches_completed": branches2, "configs_found": configs2,
       "sample2_closed_after_retry": sample2_closed,
       "sample3": sample3,
       "control_sample0_cand7_nodes": ctrl[0]["nodes"],
       "runtime_s": round(time.time() - T0, 2)}
(HERE / "audit_20261222_1107.json").write_text(json.dumps(out, indent=1))
print("configs", len(configs2) + (len(sample3["configs_found"]) if sample3 else 0),
      "runtime", out["runtime_s"], "DONE")
