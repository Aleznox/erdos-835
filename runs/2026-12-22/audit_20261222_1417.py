#!/usr/bin/env python3
"""14:17 run: smarter-filter direction. Benchmark a SAT (CaDiCaL) encoding of
single-candidate table existence against known ground truth, as a possible
sound filter/accelerator for the ~100 remaining alternative tables.
Cases: control sample0 cand7 (exactly 1 table by DLX), positive control
(original cfg3 first 3 kept; the other 3 neighbours must have tables),
sample4 first-slot indices 160-191 (DLX cap5M: 2 with table, 28 proved
empty, 2 capped/unknown). SAT model tables reverified from definitions.
UNSAT = proved empty (sound discard); timeout = unknown, never empty."""
import json, subprocess, time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
CADICAL = HERE / "cadical"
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

def candidates_for(nbs):
    ms = [S[CENTRAL]] + [S[i] for i in nbs]
    return [i for i, s in enumerate(S) if all(s.isdisjoint(m) for m in ms)]

def encode_sat(nb, forb):
    """Vars = available triples. 160 exact-one columns (120 edges + 40 orbits),
    pairwise AMO. Returns (dimacs, var_to_tid)."""
    blocked = S[CENTRAL] | S[nb]
    tids = [tid for tid in range(len(TRIPLES))
            if tid not in forb
            and not any(e in blocked for e in TRI_EDGES[tid])]
    var = {tid: i + 1 for i, tid in enumerate(tids)}
    cols = defaultdict(list)
    target = sorted(ALL_EDGES - blocked)
    eidx = {e: i for i, e in enumerate(target)}
    for tid in tids:
        for e in TRI_EDGES[tid]:
            cols[eidx[e]].append(var[tid])
        cols[120 + TRI_ORBIT[tid]].append(var[tid])
    assert len(cols) == 160
    clauses = []
    for c in range(160):
        vs = cols[c]
        assert vs, (nb, c)
        clauses.append(vs)
        for a, b in combinations(vs, 2):
            clauses.append([-a, -b])
    lines = [f"p cnf {len(tids)} {len(clauses)}"]
    lines += [" ".join(map(str, cl)) + " 0" for cl in clauses]
    return "\n".join(lines) + "\n", tids, len(clauses)

def solve_one(task):
    tag, nb, forb, truth = task
    dimacs, tids, nclauses = encode_sat(nb, forb)
    t = time.time()
    try:
        p = subprocess.run([str(CADICAL), "-q"], input=dimacs,
                           capture_output=True, text=True, timeout=10)
        wall = time.time() - t
        status = None; model = []
        for line in p.stdout.splitlines():
            if line.startswith("s "):
                status = line[2:].strip()
            elif line.startswith("v "):
                model += [int(x) for x in line[2:].split() if int(x) != 0]
        table = None
        if status == "SATISFIABLE":
            table = sorted(tids[v - 1] for v in model if v > 0)
            check_table(table, nb, forb)
        return {"tag": tag, "neighbour": nb, "truth": truth,
                "status": status, "wall_s": round(wall, 3),
                "vars": len(tids), "clauses": nclauses,
                "table": table, "returncode": p.returncode}
    except subprocess.TimeoutExpired:
        return {"tag": tag, "neighbour": nb, "truth": truth,
                "status": "TIMEOUT", "wall_s": round(time.time() - t, 3),
                "vars": len(tids), "clauses": nclauses, "table": None}

tasks = []
# control: sample0 candidate 7, exactly 1 table (DLX 4,351,301 nodes)
_, _, kept0, _, forb0, _ = setup(0)
tasks.append(("control_sample0_cand7", 7, forb0, "with_table"))
# positive control: original cfg3, keep first 3, other 3 must have tables
pos_forb = set().union(*[set(t) for t in tables[:3]])
for nb in neigh[3:]:
    tasks.append(("positive_cfg3", nb, pos_forb, "with_table"))
# sample4 indices 160-191 with DLX ground truth from audit_20261222_1407
k4, ov4, kept4, tbs4, forb4, omit4 = setup(4)
cands4 = candidates_for(kept4)
cands4.sort(key=lambda nb: (nb not in omit4, nb))
prev = json.loads((HERE / "audit_20261222_1407.json").read_text())
truth4 = {}
for r in prev["results"]:
    truth4[r["neighbour"]] = ("with_table" if r["found"] > 0 else
                              "capped_unknown" if r["capped"] else "proved_empty")
chunk = cands4[160:192]
assert set(chunk) == set(truth4), (set(chunk) ^ set(truth4))
sel = ([nb for nb in chunk if truth4[nb]=="with_table"] +
       [nb for nb in chunk if truth4[nb]=="proved_empty"][:2] +
       [nb for nb in chunk if truth4[nb]=="capped_unknown"])
for nb in sel:
    tasks.append(("sample4_160_191", nb, forb4, truth4[nb]))

print("tasks", len(tasks), flush=True)
with ThreadPoolExecutor(max_workers=4) as ex:
    results = list(ex.map(solve_one, tasks))
for r in results:
    print(r["tag"], r["neighbour"], "truth", r["truth"], "sat", r["status"],
          "wall", r["wall_s"], "vars", r["vars"], "clauses", r["clauses"],
          flush=True)

decided = [r for r in results if r["status"] in ("SATISFIABLE", "UNSATISFIABLE")]
agree = [r for r in decided if r["truth"] != "capped_unknown" and
         ((r["truth"] == "with_table") == (r["status"] == "SATISFIABLE"))]
disagree = [r for r in decided if r["truth"] != "capped_unknown" and r not in agree]
capped_resolved = [r for r in results if r["truth"] == "capped_unknown"]
walls = sorted(r["wall_s"] for r in results)
summary = {
    "tasks": len(results),
    "agree_with_ground_truth": len(agree),
    "disagree": [{"tag": r["tag"], "neighbour": r["neighbour"],
                  "truth": r["truth"], "status": r["status"]} for r in disagree],
    "capped_unknown_resolved_by_sat": [
        {"neighbour": r["neighbour"], "status": r["status"],
         "wall_s": r["wall_s"]} for r in capped_resolved],
    "sat_n": sum(1 for r in results if r["status"] == "SATISFIABLE"),
    "unsat_n": sum(1 for r in results if r["status"] == "UNSATISFIABLE"),
    "timeout_n": sum(1 for r in results if r["status"] == "TIMEOUT"),
    "wall_total_s": round(sum(walls), 2),
    "wall_median_s": walls[len(walls) // 2],
    "wall_max_s": walls[-1],
    "runtime_s": round(time.time() - T0, 2),
}
print("SUMMARY", json.dumps(summary), flush=True)
out = {"summary": summary,
       "results": [{k: v for k, v in r.items()} for r in results]}
(HERE / "audit_20261222_1417.json").write_text(json.dumps(out, indent=1))
print("DONE runtime", summary["runtime_s"], flush=True)
