#!/usr/bin/env python3
"""02:27 run: first-slot candidates 40..71 of alternative sample 0
(kept neighbours 2283-alt/3176/678, central 1121), node cap 5M each,
4 parallel workers. Capped = unknown, never empty. If the whole chunk
caps with no table, rerun the chunk at 20M before continuing (per the
02:17 checkpoint). For up to 2 candidates yielding a table: enumerate
all their tables (cap 8 solutions, 60M nodes) and test completion of
the remaining two slots exhaustively (5M/candidate). Every table and
config is reverified from the definitions below. Own DLX binary:
audit_20261222_0237_dlx.c compiled with gcc -O2."""
import json, subprocess, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIN = HERE / "audit_20261222_0237_dlx"
T0 = time.time()

# --- definitions from scratch (order 17) ---
def gen_starters(p=17):
    out = []
    def rec(free, used_d, chosen):
        if not free:
            out.append(frozenset(chosen)); return
        x = min(free)
        for y in sorted(free - {x}):
            d = min((y - x) % p, (x - y) % p)
            if d not in used_d:
                rec(free - {x, y}, used_d | {d}, chosen + [(x, y)])
    rec(set(range(1, p)), set(), [])
    return out

S = gen_starters()
assert len(S) == 3857, len(S)
TRIPLES = list(combinations(range(17), 3))
ALL_EDGES = frozenset(combinations(range(17), 2))
TRI_EDGES = [tuple(combinations(t, 2)) for t in TRIPLES]

def orbit_key(t):
    return min(tuple(sorted((x - a) % 17 for x in t)) for a in t)

ORBITS = sorted({orbit_key(t) for t in TRIPLES})
assert len(ORBITS) == 40
OIDX = {o: i for i, o in enumerate(ORBITS)}
TRI_ORBIT = [OIDX[orbit_key(t)] for t in TRIPLES]
CENTRAL = 1121

def check_table(tb, nb, forbidden):
    assert len(tb) == 40 and len(set(tb)) == 40
    assert not (set(tb) & set(forbidden))
    edge_count = Counter(e for tid in tb for e in TRI_EDGES[tid])
    assert edge_count == Counter(ALL_EDGES - S[CENTRAL] - S[nb])
    assert Counter(TRI_ORBIT[tid] for tid in tb) == Counter(range(40))

def check_config(nbs, tbs):
    matchings = [S[CENTRAL]] + [S[i] for i in nbs]
    for a, b in combinations(matchings, 2):
        assert a.isdisjoint(b)
    used = set()
    for nb, tb in zip(nbs, tbs):
        check_table(tb, nb, used)
        used |= set(tb)
    assert len(used) == 40 * len(nbs)

# --- reconstruct alternative sample 0 from stored data (read as data) ---
cfgs = json.loads((HERE / "central_six_configs.json").read_text()) + \
    json.loads((HERE / "central_six_configs_cfg3_new.json").read_text())["configs"]
cfg = cfgs[3]  # base config of the big-move enumeration; asserts below pin it
assert cfg["central"] == CENTRAL
neigh, tables = cfg["neighbours"], cfg["tables"]
assert neigh == [2283, 926, 3592, 2877, 3176, 678], neigh
check_config(neigh, tables)

seen = {}
for h in (0, 1):
    data = json.loads((HERE / f"central_bigmove_cfg3_chunk{h}.json").read_text())
    for entry in data["results"]:
        for alt in entry["alternative_tables"]:
            key = (entry["rechoose"], tuple(alt))
            if key not in seen:
                seen[key] = {i: len(set(alt) & set(tables[i]))
                             for i in range(6) if i != entry["rechoose"]}
ranked = sorted(seen.items(),
                key=lambda kv: (-sum(1 for v in kv[1].values() if v == 0),
                                sum(kv[1].values()), kv[0][0]))
sample = [(k, ov) for (k, _alt), ov in ranked
          if sum(1 for v in ov.values() if v == 0) == 2]
assert len(sample) == 102, len(sample)
k0, ov0 = sample[0]
alt0 = list(next(alt for (k, alt) in seen if k == k0 and seen[(k, alt)] == ov0))
kept_idx = [k0] + [i for i, v in ov0.items() if v == 0]
kept_nbs = [neigh[i] for i in kept_idx]
kept_tbs = [alt0] + [tables[i] for i in kept_idx[1:]]
forbidden = set().union(*[set(t) for t in kept_tbs])
assert kept_nbs == [2283, 3176, 678] and len(forbidden) == 120
check_config(kept_nbs, kept_tbs)
omitted = [neigh[i] for i, v in ov0.items() if v > 0]

def candidates_for(nbs):
    ms = [S[CENTRAL]] + [S[i] for i in nbs]
    return [i for i, s in enumerate(S) if all(s.isdisjoint(m) for m in ms)]

cands = candidates_for(kept_nbs)
cands.sort(key=lambda nb: (nb not in omitted, nb))
assert len(cands) == 375 and cands[:8] == [926, 2877, 3592, 0, 2, 7, 88, 94]
assert cands[40:72][-1] == 445  # matches the 02:27 chunk end
chunk = cands[72:104]
print("chunk indices 72..103:", chunk, flush=True)

# --- DLX driver ---
def rows_for(nb, forb):
    blocked = S[CENTRAL] | S[nb]
    target = sorted(ALL_EDGES - blocked)
    eidx = {e: i for i, e in enumerate(target)}
    rows = []
    for tid in range(len(TRIPLES)):
        if tid in forb:
            continue
        if any(e in blocked for e in TRI_EDGES[tid]):
            continue
        rows.append((tid, [eidx[e] for e in TRI_EDGES[tid]] + [120 + TRI_ORBIT[tid]]))
    return rows

def run_batch(tasks, maxsol=1, nodecap=5_000_000):
    lines = [str(len(tasks))]
    for nb, forb in tasks:
        rows = rows_for(nb, forb)
        lines.append(f"160 {len(rows)} {maxsol} {nodecap}")
        lines += [f"{tid} 4 " + " ".join(map(str, cols)) for tid, cols in rows]
    p = subprocess.run([str(BIN)], input="\n".join(lines),
                       capture_output=True, text=True, timeout=900)
    assert p.returncode == 0, p.stderr
    out_lines = [ln for ln in p.stdout.splitlines() if ln.strip()]
    results, pos = [], 0
    for nb, forb in tasks:
        head = out_lines[pos].split(); pos += 1
        found, nodes, capped = int(head[1]), int(head[2]), bool(int(head[3]))
        sols = []
        for _ in range(min(found, 64)):
            sol = sorted(map(int, out_lines[pos].split())); pos += 1
            check_table(sol, nb, forb)
            sols.append(sol)
        results.append({"neighbour": nb, "found": found, "nodes": nodes,
                        "capped": capped, "tables": sols})
    assert pos == len(out_lines)
    return results

def run_parallel(tasks, maxsol=1, nodecap=5_000_000, workers=4):
    groups = [tasks[i::workers] for i in range(workers) if tasks[i::workers]]
    start = time.time()
    with ThreadPoolExecutor(max_workers=workers) as ex:
        parts = list(ex.map(lambda g: run_batch(g, maxsol, nodecap), groups))
    by_nb = {r["neighbour"]: r for part in parts for r in part}
    return [by_nb[nb] for nb, _ in tasks], round(time.time() - start, 2)

def summarise(tag, res, wall):
    with_t = [r["neighbour"] for r in res if r["found"] > 0]
    empty = [r["neighbour"] for r in res if r["found"] == 0 and not r["capped"]]
    capped = [r["neighbour"] for r in res if r["capped"]]
    print(tag, "with_table", with_t, "proved_empty", empty,
          "capped_unknown", len(capped), "nodes", sum(r["nodes"] for r in res),
          "wall", wall, flush=True)
    return with_t, empty, capped

# control: candidate 7 is known to have exactly one table (02:17)
ctrl, _ = run_parallel([(7, forbidden)], maxsol=8, nodecap=60_000_000)
assert ctrl[0]["found"] == 1 and not ctrl[0]["capped"], ctrl[0]
print("control cand 7: exactly 1 table, nodes", ctrl[0]["nodes"], flush=True)

res, wall = run_parallel([(nb, forbidden) for nb in chunk])
for r in res:
    print("cand", r["neighbour"], "found", r["found"], "nodes", r["nodes"],
          "capped", r["capped"], flush=True)
with_t, empty, capped = summarise("chunk 72..103 @5M:", res, wall)

rerun = None
if not with_t and len(capped) == len(chunk):
    print("whole chunk capped without tables: rerun at 20M", flush=True)
    res2, wall2 = run_parallel([(nb, forbidden) for nb in chunk],
                               nodecap=20_000_000)
    for r in res2:
        print("cand20M", r["neighbour"], "found", r["found"], "nodes",
              r["nodes"], "capped", r["capped"], flush=True)
    with_t, empty, capped = summarise("chunk 72..103 @20M:", res2, wall2)
    rerun = {"results": res2, "wall_s": wall2, "nodecap": 20_000_000}
    res = res2

# --- complete branches for up to 2 candidates with a table ---
branches = []
for nb1 in [416] + [x["neighbour"] for x in res if x["found"] > 0][:2]:
    enum_res, _ = run_parallel([(nb1, forbidden)], maxsol=8,
                               nodecap=60_000_000)
    all_tables = enum_res[0]["tables"]
    print(f"candidate {nb1}: {enum_res[0]['found']} tables total"
          f" (capped={enum_res[0]['capped']}, nodes={enum_res[0]['nodes']})",
          flush=True)
    branch = {"first_neighbour": nb1,
              "tables_total_found": enum_res[0]["found"],
              "tables_enum_capped": enum_res[0]["capped"],
              "tables_enum_nodes": enum_res[0]["nodes"],
              "tables": all_tables, "per_table": []}
    for tb1 in all_tables[:2]:
        base_nbs, base_tbs = kept_nbs + [nb1], kept_tbs + [tb1]
        check_config(base_nbs, base_tbs)
        used = set().union(*[set(t) for t in base_tbs])
        assert len(used) == 160
        c2 = candidates_for(base_nbs)
        res2, wall2 = run_parallel([(nb, used) for nb in c2])
        with2, empty2, capped2 = summarise(
            f"via {nb1} second slot ({len(c2)} cands):", res2, wall2)
        third, configs = [], []
        for x in [y for y in res2 if y["found"] > 0]:
            nbs5 = base_nbs + [x["neighbour"]]
            used5 = used | set(x["tables"][0])
            assert len(used5) == 200
            c3 = candidates_for(nbs5)
            res3, wall3 = run_parallel([(nb, used5) for nb in c3])
            with3, empty3, capped3 = summarise(
                f"via {nb1}+{x['neighbour']} third slot ({len(c3)} cands):",
                res3, wall3)
            third.append({"second_neighbour": x["neighbour"],
                          "candidates": len(c3), "with_tables": with3,
                          "capped": capped3,
                          "nodes": sum(y["nodes"] for y in res3),
                          "wall_s": wall3, "results": res3})
            for y in [z for z in res3 if z["found"] > 0]:
                nbs6 = nbs5 + [y["neighbour"]]
                tbs6 = base_tbs + [x["tables"][0], y["tables"][0]]
                check_config(nbs6, tbs6)
                known = any(sorted(nbs6) == sorted(c["neighbours"])
                            for c in cfgs)
                configs.append({"neighbours": nbs6, "tables": tbs6,
                                "known": known})
                print("CONFIG central", CENTRAL, "neighbours", nbs6,
                      "known", known, flush=True)
        branch["per_table"].append({
            "second_slot": {"candidates": len(c2), "with_tables": with2,
                            "capped": capped2,
                            "nodes": sum(y["nodes"] for y in res2),
                            "wall_s": wall2, "results": res2},
            "third_slot": third, "configs_found": configs})
    branches.append(branch)

out = {"kept_neighbours": kept_nbs, "candidates_total": len(cands),
       "chunk_indices": [72, 104], "chunk": chunk, "results": res,
       "with_table": with_t, "proved_empty": empty,
       "capped_unknown": capped, "wall_s": wall,
       "rerun_20m": rerun, "branches_completed": branches,
       "found_not_completed": [x["neighbour"] for x in res
                               if x["found"] > 0][2:],
       "pending_completed_first": 416,
       "control_cand7_nodes": ctrl[0]["nodes"],
       "runtime_s": round(time.time() - T0, 2)}
(HERE / "audit_20261222_0237.json").write_text(json.dumps(out, indent=1))
print("configs", sum(len(pt["configs_found"]) for b in branches
                     for pt in b["per_table"]),
      "runtime", out["runtime_s"], "DONE")
