#!/usr/bin/env python3
"""Fresh own-code unit 2026-12-22 01:57 CET.
Next step from 01:47: for a sample of the 102 alternative cfg3 tables
compatible with exactly 2 originals (so 3 tables fixed: alt + 2
originals, 3 slots to fill), measure how many first-slot candidate
neighbours have at least one table compatible with the 3 fixed.
Exact-cover search: audit_20261222_0157_dlx.c (fresh Algorithm X,
min-column, cap 1 table, node cap per candidate, capped recorded).
Controls first: known positive (original neighbour/table) and known
negative (phase A candidate 105 of audit_20261222_0147, 0 tables).
Every table found reverified from definitions. A capped candidate is
unknown, never counted as empty."""
import json, subprocess, time
from collections import Counter
from itertools import combinations
from pathlib import Path
HERE = Path(__file__).resolve().parent
t0 = time.time(); DEADLINE = t0 + 400
NODECAP = 2_000_000

def starters(p):
    out = []
    def rec(V, D, M):
        if not V: out.append(set(M)); return
        x = min(V)
        for y in sorted(V - {x}):
            d = min(y - x, p + x - y)
            if d not in D: rec(V - {x, y}, D | {d}, M + ((x, y),))
    rec(set(range(1, p)), set(), ()); return out

S = starters(17); assert len(S) == 3857
TRIPLES = list(combinations(range(17), 3)); EDGES = set(combinations(range(17), 2))
TEDGES = [tuple(combinations(t, 2)) for t in TRIPLES]
def orbit(t): return min(tuple(sorted((x - a) % 17 for x in t)) for a in t)
ORB = [orbit(t) for t in TRIPLES]; ORBITS = sorted(set(ORB)); assert len(ORBITS) == 40
OIDX = {o: i for i, o in enumerate(ORBITS)}

cfgs = json.load(open(HERE / "central_six_configs.json")) + \
       json.load(open(HERE / "central_six_configs_cfg3_new.json"))["configs"]
assert len(cfgs) == 5
cfg = cfgs[3]; central, neigh, tables = cfg["central"], cfg["neighbours"], cfg["tables"]
assert central == 1121 and neigh == [2283, 926, 3592, 2877, 3176, 678]

def verify_table(tb, nb, forbidden):
    assert len(tb) == 40 and len(set(tb)) == 40 and not (set(tb) & forbidden)
    tris = [TRIPLES[t] for t in tb]
    assert Counter(e for t in tris for e in combinations(t, 2)) == Counter(EDGES - S[central] - S[nb])
    assert Counter(orbit(t) for t in tris) == Counter(ORBITS)

def verify_config(nbs, tbs):
    ms = [S[central]] + [S[i] for i in nbs]
    for a, b in combinations(ms, 2): assert a.isdisjoint(b)
    used = set()
    for nb, tb in zip(nbs, tbs):
        verify_table(tb, nb, used); used.update(tb)
    assert len(used) == 240

verify_config(neigh, tables)

def task_rows(nb, forbidden):
    forb_edges = S[central] | S[nb]
    target = sorted(EDGES - forb_edges); eidx = {e: i for i, e in enumerate(target)}
    rows = []
    for tid in range(len(TRIPLES)):
        if tid in forbidden or any(e in forb_edges for e in TEDGES[tid]): continue
        rows.append((tid, [eidx[e] for e in TEDGES[tid]] + [120 + OIDX[ORB[tid]]]))
    assert all(len(c) == 4 for _, c in rows)
    return rows

def run_tasks(tasks):
    """tasks: list of (nb, forbidden). Returns list of dicts."""
    inp = [str(len(tasks))]
    for nb, forbidden in tasks:
        rows = task_rows(nb, forbidden)
        inp.append(f"160 {len(rows)} 1 {NODECAP}")
        inp += [f"{tid} 4 " + " ".join(map(str, c)) for tid, c in rows]
    p = subprocess.run([str(HERE / "audit_20261222_0157_dlx")],
                       input="\n".join(inp), capture_output=True, text=True, timeout=300)
    assert p.returncode == 0, p.stderr
    lines = [ln for ln in p.stdout.splitlines() if ln.strip()]
    out, i = [], 0
    for nb, forbidden in tasks:
        parts = lines[i].split(); i += 1
        assert parts[0] == "task"
        found, nodes, capped = int(parts[1]), int(parts[2]), int(parts[3])
        sol = None
        if found > 0:
            sol = sorted(map(int, lines[i].split())); i += 1
            verify_table(sol, nb, forbidden)
        out.append({"neighbour": nb, "found": found, "nodes": nodes,
                    "capped": bool(capped), "table": sol})
    assert i == len(lines)
    return out

# --- controls ---
# positive: neighbour 0 with other 5 original tables forbidden -> original table exists
forb_pos = set().union(*[set(tables[i]) for i in range(1, 6)])
# negative: phase A of 01:47, kept alt(678)+2283/926/3592/2877, candidate 105 -> 0 tables
tasks_bm = []
for h in (0, 1):
    tasks_bm += json.load(open(HERE / f"central_bigmove_cfg3_chunk{h}.json"))["results"]
seen = {}
for t in tasks_bm:
    for alt in t["alternative_tables"]:
        key = (t["rechoose"], tuple(alt))
        if key not in seen:
            verify_table(list(alt), neigh[t["rechoose"]], set())
            seen[key] = {i: len(set(alt) & set(tables[i])) for i in range(6) if i != t["rechoose"]}
assert len(seen) == 107
ranked = sorted(seen.items(), key=lambda kv: (-sum(1 for v in kv[1].values() if v == 0),
                                              sum(kv[1].values()), kv[0][0]))
(kA, altA), ovA = ranked[0]
keptA = [kA] + [i for i, v in ovA.items() if v == 0]
forb_neg = set(altA).union(*[set(tables[i]) for i in keptA[1:]])
ctrl = run_tasks([(neigh[0], forb_pos), (105, forb_neg)])
print("controls pos", ctrl[0]["found"], ctrl[0]["nodes"],
      "neg", ctrl[1]["found"], ctrl[1]["nodes"], "capped", ctrl[1]["capped"], flush=True)
assert ctrl[0]["found"] == 1 and not ctrl[0]["capped"]
assert ctrl[1]["found"] == 0 and not ctrl[1]["capped"]

def candidates(kept_nbs):
    ms = [S[central]] + [S[i] for i in kept_nbs]
    return [i for i, s in enumerate(S) if all(s.isdisjoint(m) for m in ms)]

sample = [(k, alt, ov) for (k, alt), ov in ranked
          if sum(1 for v in ov.values() if v == 0) == 2]
assert len(sample) == 102
print("sample order (rechoose,total_overlap):",
      [(k, sum(ov.values())) for k, _, ov in sample[:12]], flush=True)

out = {"central": central, "neighbours": neigh,
       "controls": {"positive_found": ctrl[0]["found"], "positive_nodes": ctrl[0]["nodes"],
                    "negative_found": ctrl[1]["found"], "negative_nodes": ctrl[1]["nodes"]},
       "nodecap_per_candidate": NODECAP, "alts": []}
def save():
    out["runtime_s"] = round(time.time() - t0, 2)
    (HERE / "audit_20261222_0157.json").write_text(json.dumps(out, indent=1))

MAX_ALTS = 12
for idx, (k, alt, ov) in enumerate(sample[:MAX_ALTS]):
    if time.time() > DEADLINE:
        print("deadline before alt", idx, flush=True); break
    kept_idx = [k] + [i for i, v in ov.items() if v == 0]
    kept_nbs = [neigh[i] for i in kept_idx]
    forbidden = set(alt).union(*[set(tables[i]) for i in kept_idx[1:]])
    assert len(forbidden) == 120
    omitted = [neigh[i] for i, v in ov.items() if v > 0]
    cands = candidates(kept_nbs)
    cands.sort(key=lambda nb: (nb not in omitted, nb))
    ta = time.time()
    res = run_tasks([(nb, forbidden) for nb in cands])
    with_t = [r for r in res if r["found"] > 0]
    capped = [r for r in res if r["capped"]]
    rec = {"sample_index": idx, "rechoose": k, "neighbour": neigh[k],
           "overlap": {str(i): v for i, v in ov.items()},
           "total_overlap": sum(ov.values()), "kept_neighbours": kept_nbs,
           "omitted_neighbours": omitted, "first_candidates": len(cands),
           "with_tables": len(with_t), "capped": len(capped),
           "total_nodes": sum(r["nodes"] for r in res),
           "max_nodes": max(r["nodes"] for r in res),
           "with_table_neighbours": [r["neighbour"] for r in with_t],
           "example_tables": {str(r["neighbour"]): r["table"] for r in with_t[:5]},
           "s": round(time.time() - ta, 2)}
    out["alts"].append(rec); save()
    print(f"alt {idx} rechoose {k} neigh {neigh[k]} overlap {ov} "
          f"cands {len(cands)} with_tables {len(with_t)} capped {len(capped)} "
          f"nodes {rec['total_nodes']} s {rec['s']} elapsed {round(time.time()-t0,1)}",
          flush=True)

save()
print(json.dumps({kk: vv for kk, vv in out.items() if kk != "alts"}, indent=1))
print("alts_done", len(out["alts"]),
      "with_tables_dist", [a["with_tables"] for a in out["alts"]],
      "capped_dist", [a["capped"] for a in out["alts"]],
      "runtime_s", out["runtime_s"])
print("DONE")
