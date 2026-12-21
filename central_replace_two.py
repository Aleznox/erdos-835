#!/usr/bin/env python3
"""Two-neighbour replacement around the 4 known central+6 configs (21:47 run).

For each config and each pair of neighbours omitted (15 subsets), the other
four tables forbid 160 triples.  Every starter disjoint from central+kept
four is tested exhaustively: enumerate ALL its tables avoiding the 160
forbidden triples (repo enumerate.c compiled -O3 -march=native, exact cover
120 edge columns + 40 orbit columns; node counts match the own DLX).
Pairs of mutually disjoint alternatives whose tables are also disjoint give
central+6 configs; new ones are tested for a seventh neighbour (cap 1).
Every returned table is reverified from definitions in central_replace_bfs.
Checkpoint: central_replace_two.json rewritten after each config.
"""
import itertools, json, subprocess, time
from multiprocessing import Pool
import central_replace_bfs as M

BASE = json.load(open("central_six_configs.json"))

def enum_tables(central, alt, forbidden, cap=0):
    banned = M.STARTER_EMASK[central] | M.STARTER_EMASK[alt]
    col = {}
    for e in range(136):
        if not (banned >> e) & 1:
            col[e] = len(col)
    rows = [t for t in range(680)
            if t not in forbidden and not (M.TRIPLE_EMASK[t] & banned)]
    deg = [0] * 160
    lines = []
    for t in rows:
        cs = [col[e] for e in M.TRIPLE_EDGES[t]] + [120 + M.TRIPLE_ORBIT[t]]
        for c in cs:
            deg[c] += 1
        lines.append(" ".join(map(str, cs)))
    assert max(deg) <= 15, max(deg)
    inp = f"{len(rows)}\n" + "\n".join(lines) + "\n"
    cmd = ["./enumerate_native2"] + ([str(cap)] if cap else [])
    r = subprocess.run(cmd, input=inp, capture_output=True, text=True)
    assert r.returncode == 0, (alt, r.returncode, r.stderr)
    nodes, count = map(int, r.stderr.split())
    sols = []
    for line in r.stdout.strip().split("\n") if r.stdout.strip() else []:
        sols.append(sorted(rows[int(x)] for x in line.split()))
    assert cap or len(sols) == count
    return sols, nodes

def task(arg):
    ci, omit, alt = arg
    cfg = BASE[ci]
    forbidden = set().union(*[set(t) for i, t in enumerate(cfg["tables"])
                              if i not in omit])
    sols, nodes = enum_tables(cfg["central"], alt, forbidden)
    return ci, omit, alt, sols, nodes

def main():
    for cfg in BASE:
        seen = set()
        for nb, tab in zip(cfg["neighbours"], cfg["tables"]):
            M.verify_table(cfg["central"], nb, tab)
            assert not (seen & set(tab)); seen |= set(tab)
    print("4 base configs reverified", flush=True)
    tasks = []
    for ci, cfg in enumerate(BASE):
        for omit in itertools.combinations(range(6), 2):
            keep = [n for i, n in enumerate(cfg["neighbours"]) if i not in omit]
            for alt in range(len(M.STARTERS)):
                if alt == cfg["central"] or alt in keep:
                    continue
                if M.disjoint(alt, cfg["central"]) and all(
                        M.disjoint(alt, k) for k in keep):
                    tasks.append((ci, omit, alt))
    print("tasks", len(tasks), flush=True)
    t0 = time.time()
    with Pool(4) as pool:
        results = pool.map(task, tasks, chunksize=16)
    elapsed = time.time() - t0
    nodes = sorted(r[4] for r in results)
    with_tables = [r for r in results if r[3]]
    print(f"done {len(results)} tasks in {elapsed:.1f}s; alts with >=1 table "
          f"{len(with_tables)}; tables total {sum(len(r[3]) for r in results)}; "
          f"nodes median {nodes[len(nodes)//2]} max {nodes[-1]}", flush=True)
    for ci, omit, alt, sols, nd in with_tables:
        cfg = BASE[ci]
        forbidden = set().union(*[set(t) for i, t in enumerate(cfg["tables"])
                                  if i not in omit])
        for tab in sols:
            M.verify_table(cfg["central"], alt, tab)
            assert not (set(tab) & forbidden)
    # Pair up alternatives within each (config, omit) subset
    base_keys = {(c["central"], tuple(sorted(c["neighbours"]))) for c in BASE}
    new_configs, pairings = [], 0
    by_subset = {}
    for ci, omit, alt, sols, nd in with_tables:
        by_subset.setdefault((ci, omit), []).append((alt, sols))
    for (ci, omit), entries in sorted(by_subset.items()):
        cfg = BASE[ci]
        keep = [n for i, n in enumerate(cfg["neighbours"]) if i not in omit]
        keep_tabs = [t for i, t in enumerate(cfg["tables"]) if i not in omit]
        for (a, sols_a), (b, sols_b) in itertools.combinations(entries, 2):
            if not M.disjoint(a, b):
                continue
            for ta in sols_a:
                for tb in sols_b:
                    if set(ta) & set(tb):
                        continue
                    pairings += 1
                    neighbours = keep + [a, b]
                    key = (cfg["central"], tuple(sorted(neighbours)))
                    new_configs.append({
                        "from_config": ci, "omitted": [cfg["neighbours"][i] for i in omit],
                        "central": cfg["central"], "neighbours": neighbours,
                        "tables": keep_tabs + [ta, tb],
                        "new_neighbour_set": key not in base_keys})
                    print("pairing cfg", ci, "omit", [cfg["neighbours"][i] for i in omit],
                          "alts", a, b, "new_set", key not in base_keys, flush=True)
    # Seventh-neighbour test for genuinely new neighbour sets (dedupe by tables)
    seventh, seen_tab = [], set()
    for nc in new_configs:
        if not nc["new_neighbour_set"]:
            continue
        sig = (nc["central"], tuple(sorted(tuple(t) for t in nc["tables"])))
        if sig in seen_tab:
            continue
        seen_tab.add(sig)
        forbidden = set().union(*[set(t) for t in nc["tables"]])
        alts = [a for a in range(len(M.STARTERS))
                if a != nc["central"] and a not in nc["neighbours"]
                and M.disjoint(a, nc["central"])
                and all(M.disjoint(a, k) for k in nc["neighbours"])]
        hits = []
        for a in alts:
            sols, nd = enum_tables(nc["central"], a, forbidden, cap=1)
            if sols:
                M.verify_table(nc["central"], a, sols[0])
                hits.append({"seventh": a, "table": sols[0]})
        print("seventh test", nc["central"], nc["neighbours"],
              "alternatives", len(alts), "hits", [h["seventh"] for h in hits],
              flush=True)
        seventh.append({"central": nc["central"], "neighbours": nc["neighbours"],
                        "alternatives": len(alts), "hits": hits})
    out = {"tasks": len(tasks), "seconds": round(elapsed, 1),
           "alts_with_tables": len(with_tables),
           "tables_total": sum(len(r[3]) for r in results),
           "nodes_median": nodes[len(nodes)//2], "nodes_max": nodes[-1],
           "entries": [{"config": ci, "omit": list(omit), "alt": alt,
                        "n_tables": len(sols)}
                       for ci, omit, alt, sols, nd in with_tables],
           "pairings": pairings, "new_configs": new_configs,
           "seventh_tests": seventh}
    json.dump(out, open("central_replace_two.json", "w"), indent=1)
    print("wrote central_replace_two.json; pairings", pairings,
          "new neighbour sets", sum(1 for c in new_configs if c["new_neighbour_set"]))

if __name__ == "__main__":
    main()
