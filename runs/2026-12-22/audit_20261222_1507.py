#!/usr/bin/env python3
"""15:07 run: dead-state memoisation for DLX table-existence proofs.

State = uncovered-column set (160 bits) fully determines the subproblem,
so memoising fully-explored dead states is sound. Modes: 0 baseline MRV,
1 measure distinct visited states, 2 prune exact dead states.
Ground truth (audit_20261222_1407/1437): sample4 empties 1643/1645/1651/
1655, tables 1672/1757; positive cfg3 candidates 2877/3176; sample0
candidate 7 table. Cap 6M nodes, maxsol 1. Every table reverified from
definitions; any mode contradicting ground truth fails loud.
Also records two discarded probes from this run (see checkpoint): plain
MILP (scipy/HiGHS, 30 s timeout on empty 1643 and on table 1672) and
mod-p consistency of the exact-cover system (consistent for p in
2,3,5,7,11,13 on all 9 known candidates, ranks 136 mod 2 / 152 odd p).
Setup code copied from audit_20261222_1437.py (definitions unchanged).
"""
import json, random, subprocess, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIN = HERE / "audit_20261222_1507_dlx"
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


def run_mode(mode):
    lines = [str(len(TASKS))]
    for case, nb, truth, forb in TASKS:
        rows = rows_for(nb, forb)
        lines.append(f"160 {len(rows)} 1 {CAP}")
        lines += [f"{tid} 4 " + " ".join(map(str, c)) for tid, c in rows]
    t = time.time()
    p = subprocess.run([str(BIN), str(mode)], input="\n".join(lines),
                       capture_output=True, text=True, timeout=600)
    assert p.returncode == 0, p.stderr
    wall = round(time.time() - t, 2)
    out, pos, results = [l for l in p.stdout.splitlines() if l.strip()], 0, []
    for case, nb, truth, forb in TASKS:
        head = out[pos].split(); pos += 1
        assert head[0] == "RESULT"
        found, nodes, capped = int(head[1]), int(head[2]), bool(int(head[3]))
        distinct, dup, pruned, tfull = map(int, head[4:8])
        if found:
            sol = sorted(map(int, out[pos].split())); pos += 1
            check_table(sol, nb, forb)
        if truth == "empty":
            assert found == 0 and not capped, (mode, nb, found, capped)
        else:
            assert found == 1, (mode, nb, found, capped)
        results.append({"case": case, "neighbour": nb, "truth": truth,
                        "found": found, "nodes": nodes, "capped": capped,
                        "distinct": distinct, "dup": dup, "pruned": pruned,
                        "table_full": tfull})
        print(f"mode{mode} {case} {nb} {truth} found={found} nodes={nodes} "
              f"distinct={distinct} dup={dup} pruned={pruned} tfull={tfull}",
              flush=True)
    assert pos == len(out)
    print(f"mode{mode} wall={wall}", flush=True)
    return {"mode": mode, "wall_s": wall, "results": results}

modes = [run_mode(m) for m in (0, 1, 2)]
out = {"cap": CAP, "modes": modes, "runtime_s": round(time.time() - T0, 2)}
(HERE / "audit_20261222_1507.json").write_text(json.dumps(out, indent=1))
print("runtime", out["runtime_s"], "DONE")
