#!/usr/bin/env python3
"""Independent re-verification of the new central+6 configs found in the
22:27 run (alternative 65) and exhaustive seventh-neighbour test for each
unique config, with the fresh solver written this run."""
import json, subprocess, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIN = HERE / "audit_20261222_2227_solver"
P, CENTRAL = 17, 1121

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
TRIPLES = list(combinations(range(P), 3))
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
    return used

def solve_one(task):
    nb, forb = task
    blocked = S[CENTRAL] | S[nb]
    target = sorted(EDGES - blocked)
    eidx = {e: i for i, e in enumerate(target)}
    rows = []
    for tid in range(680):
        if tid in forb: continue
        es = TRI_EDGES[tid]
        if any(e in blocked for e in es): continue
        rows.append((tid, [eidx[e] for e in es] + [120 + TRI_ORBIT[tid]]))
    inp = [f"160 {len(rows)} 1 60000000"]
    inp += [f"{tid} 4 " + " ".join(map(str, cols)) for tid, cols in rows]
    p = subprocess.run([str(BIN)], input="\n".join(inp), capture_output=True,
                       text=True, timeout=300)
    assert p.returncode == 0, p.stderr
    lines = [l for l in p.stdout.splitlines() if l.strip()]
    found, nodes, capped = lines[0].split()
    sols = []
    for l in lines[1:]:
        sol = sorted(map(int, l.split())); check_table(sol, nb, forb); sols.append(sol)
    return {"neighbour": nb, "found": int(found), "nodes": int(nodes),
            "capped": bool(int(capped)), "tables": sols}

data = json.loads((HERE / "audit_20261222_2227.json").read_text())
print("branches_pending", data["branches_pending"], "configs_raw", len(data["configs_found"]))
uniq = {}
for c in data["configs_found"]:
    check_config(c["neighbours"], c["tables"])
    key = tuple(sorted(c["neighbours"]))
    # canonical table set per neighbour
    canon = tuple(sorted((nb, tuple(sorted(tb))) for nb, tb in zip(c["neighbours"], c["tables"])))
    uniq.setdefault(key, {"neighbours": c["neighbours"], "tables": c["tables"], "canon": canon})
print("unique neighbour sets", [list(k) for k in uniq])

out = {"unique_configs": [], "runtime_s": 0.0}
t0 = time.time()
for key, c in uniq.items():
    used = check_config(c["neighbours"], c["tables"])
    ms = [S[CENTRAL]] + [S[i] for i in c["neighbours"]]
    cands = [i for i, s in enumerate(S) if all(s.isdisjoint(m) for m in ms)]
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(solve_one, [(nb, used) for nb in cands]))
    with_table = [r["neighbour"] for r in res if r["found"] > 0]
    capped = [r["neighbour"] for r in res if r["capped"]]
    print("config", list(key), "seventh_candidates", len(cands),
          "with_table", with_table, "capped", capped,
          "nodes", sum(r["nodes"] for r in res), flush=True)
    out["unique_configs"].append({
        "neighbours": c["neighbours"], "tables": c["tables"],
        "seventh_candidates": cands, "seventh_with_table": with_table,
        "seventh_capped": capped, "seventh_results": res})
out["runtime_s"] = round(time.time() - t0, 2)
(HERE / "audit_20261222_2227_verify7.json").write_text(json.dumps(out, indent=1))
print("DONE runtime", out["runtime_s"])
