#!/usr/bin/env python3
"""Own implementation from definitions (21:37 run).

Vertices Z/17. Starter = perfect matching of nonzero residues using each
circular distance 1..8 once. Triple index = lexicographic combination of
3 vertices from 0..16. Table for (central, neighbour) = 40 triples, one per
translation orbit, covering each edge outside both matchings exactly once.
Search: from known central+6 configs, omit one neighbour, try every starter
disjoint from central+remaining five as replacement, exact-cover cap 1
avoiding the 200 triples already used; test any new config for a seventh.
"""
import itertools, json, sys, time
import subprocess

# --- starters: recursive, smallest free vertex, partner increasing ---
STARTERS = []
def gen(free, used_dist, edges):
    if not free:
        STARTERS.append(tuple(edges)); return
    v = min(free)
    for u in sorted(free):
        if u == v: continue
        d = min((u - v) % 17, (v - u) % 17)
        if d in used_dist: continue
        gen(free - {v, u}, used_dist | {d}, edges + [(v, u)])
gen(set(range(1, 17)), set(), [])

EDGE_ID = {e: i for i, e in enumerate(itertools.combinations(range(17), 2))}
TRIPLES = list(itertools.combinations(range(17), 3))
def orbit_key(t):
    return min(tuple(sorted((x + s) % 17 for x in t)) for s in range(17))
ORBITS = sorted({orbit_key(t) for t in TRIPLES})
ORBIT_ID = {o: i for i, o in enumerate(ORBITS)}
TRIPLE_ORBIT = [ORBIT_ID[orbit_key(t)] for t in TRIPLES]
TRIPLE_EDGES = [tuple(EDGE_ID[e] for e in itertools.combinations(t, 2)) for t in TRIPLES]
TRIPLE_EMASK = [sum(1 << e for e in es) for es in TRIPLE_EDGES]
STARTER_EMASK = [sum(1 << EDGE_ID[tuple(sorted(e))] for e in s) for s in STARTERS]
ALL_EDGES = (1 << 136) - 1

def verify_table(central, neighbour, table):
    assert len(table) == 40 and len(set(table)) == 40
    assert len({TRIPLE_ORBIT[t] for t in table}) == 40, "orbit"
    cov = 0
    for t in table:
        assert not (TRIPLE_EMASK[t] & cov), "edge twice"
        cov |= TRIPLE_EMASK[t]
    expect = ALL_EDGES & ~STARTER_EMASK[central] & ~STARTER_EMASK[neighbour]
    assert cov == expect, "coverage"

def find_table(central, neighbour, forbidden, node_cap=2_000_000):
    """Exact cover cap 1; forbidden = set of triple indices. Returns (table|None, nodes)."""
    banned = STARTER_EMASK[central] | STARTER_EMASK[neighbour]
    by_orbit = [[] for _ in range(40)]
    for t in range(680):
        if t in forbidden: continue
        if TRIPLE_EMASK[t] & banned: continue
        by_orbit[TRIPLE_ORBIT[t]].append(t)
    nodes = 0
    chosen = []
    sys.setrecursionlimit(10000)
    def rec(covered, orbits_left):
        nonlocal nodes
        nodes += 1
        if nodes > node_cap: raise TimeoutError
        if orbits_left == 0: return True
        # MRV over orbits
        best, best_viable = -1, None
        m = orbits_left
        while m:
            lsb = m & -m; o = lsb.bit_length() - 1; m ^= lsb
            viable = [t for t in by_orbit[o] if not (TRIPLE_EMASK[t] & covered)]
            if not viable: return False
            if best_viable is None or len(viable) < len(best_viable):
                best, best_viable = o, viable
                if len(viable) == 1: break
        for t in best_viable:
            chosen.append(t)
            if rec(covered | TRIPLE_EMASK[t], orbits_left & ~(1 << best)):
                return True
            chosen.pop()
        return False
    ok = rec(0, (1 << 40) - 1)
    return (sorted(chosen) if ok else None), nodes

def disjoint(a, b):
    return not (STARTER_EMASK[a] & STARTER_EMASK[b])

def task(arg):
    ci, omit, alt, central, keep_neighbours, forbidden = arg
    table, nodes = find_table(central, alt, set(forbidden))
    return ci, omit, alt, table, nodes

def main():
    print("starters", len(STARTERS), "orbits", len(ORBITS), "triples", len(TRIPLES))
    assert len(STARTERS) == 3857 and len(ORBITS) == 40
    base = json.load(open("central_six_configs.json"))
    for cfg in base:
        ms = [cfg["central"]] + cfg["neighbours"]
        for a, b in itertools.combinations(ms, 2):
            assert disjoint(a, b), (a, b)
        seen = set()
        for nb, tab in zip(cfg["neighbours"], cfg["tables"]):
            verify_table(cfg["central"], nb, tab)
            assert not (seen & set(tab)); seen |= set(tab)
    print("4 known configs reverified from definitions; starter/triple indexing matches")
    if len(sys.argv) > 1 and sys.argv[1] == "calibrate":
        cfg = base[0]
        forbidden = set().union(*[set(t) for i, t in enumerate(cfg["tables"]) if i != 0])
        t0 = time.time(); tab, nodes = find_table(cfg["central"], cfg["neighbours"][0], forbidden)
        print("control omit0 re-find original neighbour:", tab is not None, "nodes", nodes,
              "sec", round(time.time() - t0, 3))
        if tab: verify_table(cfg["central"], cfg["neighbours"][0], tab)
        return
    # Build replacement tasks for all 4 configs
    tasks = []
    for ci, cfg in enumerate(base):
        for omit in range(6):
            keep = [n for i, n in enumerate(cfg["neighbours"]) if i != omit]
            forbidden = sorted(set().union(*[set(t) for i, t in enumerate(cfg["tables"]) if i != omit]))
            for alt in range(len(STARTERS)):
                if alt in keep or alt == cfg["central"]: continue
                if disjoint(alt, cfg["central"]) and all(disjoint(alt, k) for k in keep):
                    tasks.append((ci, omit, alt, cfg["central"], keep, forbidden))
    print("replacement tasks", len(tasks), flush=True)
    def run_batch(batch, tag):
        with open(f"bfs_{tag}_tasks.txt","w") as f:
            f.write(f"{len(batch)}\n")
            for central, alt, forbidden in batch:
                f.write(f"{central} {alt} {len(forbidden)} " + " ".join(map(str,forbidden)) + "\n")
        t0=time.time()
        subprocess.run(["./central_dlx", f"bfs_{tag}_tasks.txt", f"bfs_{tag}_out.txt"], check=True)
        el=time.time()-t0
        res=[]
        for line in open(f"bfs_{tag}_out.txt"):
            p=list(map(int,line.split()))
            res.append((p[0], p[3:] if p[1] else None, p[2]))
        assert len(res)==len(batch)
        return res, el
    batch=[(t[3], t[2], t[5]) for t in tasks]
    raw, elapsed = run_batch(batch, "replace")
    results=[(tasks[i][0], tasks[i][1], raw[i][0], raw[i][1], raw[i][2]) for i in range(len(tasks))]
    found=[r for r in results if r[3] is not None]
    nodes=sorted(r[4] for r in results)
    print(f"done {len(results)} tasks in {elapsed:.1f}s, found {len(found)}, nodes median {nodes[len(nodes)//2]} max {nodes[-1]}")
    new_configs=[]
    seen_keys={(c["central"], tuple(sorted(c["neighbours"]))) for c in base}
    for ci, omit, alt, table, nd in found:
        cfg=base[ci]
        verify_table(cfg["central"], alt, table)
        neighbours=[n for i,n in enumerate(cfg["neighbours"]) if i!=omit]+[alt]
        tables=[t for i,t in enumerate(cfg["tables"]) if i!=omit]+[table]
        key=(cfg["central"], tuple(sorted(neighbours)))
        is_new=key not in seen_keys; seen_keys.add(key)
        print("found cfg",ci,"omit",cfg["neighbours"][omit],"alt",alt,"new_neighbour_set",is_new)
        new_configs.append({"from_config":ci,"omitted":cfg["neighbours"][omit],
            "central":cfg["central"],"neighbours":neighbours,"tables":tables,
            "new_neighbour_set":is_new})
    seventh=[]
    for nc in new_configs:
        if not nc["new_neighbour_set"]: continue
        forbidden=sorted(set().union(*[set(t) for t in nc["tables"]]))
        alts=[a for a in range(len(STARTERS))
              if a!=nc["central"] and a not in nc["neighbours"]
              and disjoint(a,nc["central"]) and all(disjoint(a,k) for k in nc["neighbours"])]
        raw2, el2 = run_batch([(nc["central"],a,forbidden) for a in alts], f"seventh_{nc['central']}_{nc['neighbours'][-1]}")
        hits=[]
        for a,tab,nd in raw2:
            if tab is not None:
                verify_table(nc["central"], a, tab)
                hits.append({"seventh":a,"table":tab})
        print("seventh test central",nc["central"],"neighbours",nc["neighbours"],
              "alternatives",len(alts),"hits",[h["seventh"] for h in hits],f"{el2:.1f}s")
        seventh.append({"neighbours":nc["neighbours"],"alternatives":len(alts),"hits":hits})
    out = {"tasks": len(tasks), "seconds": round(elapsed, 1), "found": len(found),
           "nodes_median": nodes[len(nodes)//2], "nodes_max": nodes[-1],
           "new_configs": new_configs, "seventh_tests": seventh}
    json.dump(out, open("central_replace_bfs.json", "w"), indent=1)
    print("wrote central_replace_bfs.json")

if __name__ == "__main__":
    main()
