#!/usr/bin/env python3
"""Fresh own-code unit 2026-12-22 01:47 CET.
Next step from 01:37: try to complete the 3 freed neighbours for the
107 distinct alternative tables of cfg3 (big-move chunk0+1).
Cheap exact diagnostic first: overlap of each distinct alt table with
the other 5 original cfg3 tables. Result drives the bounded search:
alts compatible with 4 originals need 1 slot filled (exhaustive over
all candidate neighbours), alts compatible with 3 need 2 slots
(bounded DFS, caps/deadline recorded, incompleteness never hidden).
Tables enumerated with the local dlx_fresh exact-cover binary
(inspected: Algorithm X, min-column, cap argument); every table and
any completed config reverified from definitions in this script.
No solution found in a capped/incomplete search proves nothing."""
import json, subprocess, time
from collections import Counter
from itertools import combinations
from pathlib import Path
HERE = Path(__file__).resolve().parent
t0 = time.time(); DEADLINE = t0 + 420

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
known = {tuple(sorted(c["neighbours"])) for c in cfgs if c["central"] == central}

# distinct alt tables + overlap diagnostic
tasks = []
for h in (0, 1):
    tasks += json.load(open(HERE / f"central_bigmove_cfg3_chunk{h}.json"))["results"]
seen = {}
for t in tasks:
    for alt in t["alternative_tables"]:
        key = (t["rechoose"], tuple(alt))
        if key not in seen:
            verify_table(list(alt), neigh[t["rechoose"]], set())
            seen[key] = {i: len(set(alt) & set(tables[i])) for i in range(6) if i != t["rechoose"]}
assert len(seen) == 107
zeros_dist = Counter(sum(1 for v in ov.values() if v == 0) for ov in seen.values())
print("distinct_alts", len(seen), "zeros_dist", dict(sorted(zeros_dist.items())), flush=True)
ranked = sorted(seen.items(), key=lambda kv: (-sum(1 for v in kv[1].values() if v == 0),
                                              sum(kv[1].values()), kv[0][0]))
for (k, alt), ov in ranked[:6]:
    print("ranked rechoose", k, "neigh", neigh[k], "overlap", ov, flush=True)

def dlx_tables(nb, forbidden, cap, timeout=30):
    """All (up to cap) tables for (central, nb) avoiding forbidden triple ids."""
    forb_edges = S[central] | S[nb]
    target = sorted(EDGES - forb_edges); eidx = {e: i for i, e in enumerate(target)}
    rows = []
    for tid in range(len(TRIPLES)):
        if tid in forbidden or any(e in forb_edges for e in TEDGES[tid]): continue
        rows.append((tid, [eidx[e] for e in TEDGES[tid]] + [120 + OIDX[ORB[tid]]]))
    inp = [f"160 {len(rows)} {cap}"] + [f"{tid} {len(c)} " + " ".join(map(str, c)) for tid, c in rows]
    p = subprocess.run([str(HERE / "dlx_fresh")], input="\n".join(inp),
                       capture_output=True, text=True, timeout=timeout)
    sols = [sorted(map(int, ln.split())) for ln in p.stdout.splitlines() if ln.strip()]
    nodes = int(p.stderr.split()[1])
    for s in sols: verify_table(s, nb, forbidden)
    return sols, nodes, len(rows)

def candidates(kept_nbs):
    ms = [S[central]] + [S[i] for i in kept_nbs]
    return [i for i, s in enumerate(S) if all(s.isdisjoint(m) for m in ms)]

out = {"central": central, "neighbours": neigh, "distinct_alts": len(seen),
       "zeros_dist": {str(k): v for k, v in sorted(zeros_dist.items())}, "attempts": []}

def save():
    out["runtime_s"] = round(time.time() - t0, 2)
    (HERE / "audit_20261222_0147.json").write_text(json.dumps(out, indent=1))

# Phase A: alt compatible with 4 originals -> 1 slot, exhaustive
(k, alt), ov = ranked[0]
assert sum(1 for v in ov.values() if v == 0) == 4
kept_idx = [k] + [i for i, v in ov.items() if v == 0]
kept_nbs = [neigh[i] for i in kept_idx]
kept_tbs = [list(alt)] + [tables[i] for i in kept_idx[1:]]
forbidden = set().union(*[set(t) for t in kept_tbs]); assert len(forbidden) == 200
cands = candidates(kept_nbs)
att = {"phase": "one_slot_exhaustive", "rechoose": k, "overlap": {str(i): v for i, v in ov.items()},
       "kept_neighbours": kept_nbs, "candidates": len(cands), "per_candidate": [], "solutions": []}
print("phaseA candidates", len(cands), flush=True)
for nb in cands:
    ct = time.time()
    sols, nodes, nrows = dlx_tables(nb, forbidden, cap=100000, timeout=60)
    att["per_candidate"].append({"neighbour": nb, "rows": nrows, "nodes": nodes,
                                 "tables": len(sols), "s": round(time.time() - ct, 3)})
    for s in sols:
        nbs, tbs = kept_nbs + [nb], kept_tbs + [s]
        verify_config(nbs, tbs)
        att["solutions"].append({"neighbours": nbs, "tables": tbs,
                                 "is_known_config": tuple(sorted(nbs)) in known})
    print("A cand", nb, "rows", nrows, "nodes", nodes, "tables", len(sols),
          "elapsed", round(time.time() - t0, 1), flush=True)
att["exhaustive"] = True
att["total_nodes"] = sum(c["nodes"] for c in att["per_candidate"])
out["attempts"].append(att); save()
print("phaseA done solutions", len(att["solutions"]), "nodes", att["total_nodes"], flush=True)

# Phase B: alts compatible with 3 originals -> 2 slots, bounded DFS
for (k, alt), ov in ranked[1:5]:
    assert sum(1 for v in ov.values() if v == 0) == 3
    if time.time() > DEADLINE - 30:
        out["attempts"].append({"phase": "two_slots", "rechoose": k, "skipped_deadline": True}); save(); continue
    kept_idx = [k] + [i for i, v in ov.items() if v == 0]
    kept_nbs = [neigh[i] for i in kept_idx]
    kept_tbs = [list(alt)] + [tables[i] for i in kept_idx[1:]]
    forbidden = set().union(*[set(t) for t in kept_tbs]); assert len(forbidden) == 160
    omitted = [neigh[i] for i, v in ov.items() if v > 0]
    cands = candidates(kept_nbs)
    cands.sort(key=lambda nb: (nb not in omitted, nb))  # omitted originals first
    att = {"phase": "two_slots_bounded", "rechoose": k, "overlap": {str(i): v for i, v in ov.items()},
           "kept_neighbours": kept_nbs, "first_candidates": len(cands),
           "table_cap_per_candidate": 30, "first_tried": 0, "first_with_tables": 0,
           "second_tried": 0, "capped_any": False, "deadline_hit": False, "solutions": []}
    print("phaseB rechoose", k, "first_candidates", len(cands), flush=True)
    for nb1 in cands:
        if att["solutions"] or time.time() > DEADLINE:
            att["deadline_hit"] = time.time() > DEADLINE and not att["solutions"]; break
        try:
            sols1, nodes1, _ = dlx_tables(nb1, forbidden, cap=31, timeout=20)
        except subprocess.TimeoutExpired:
            att["capped_any"] = True; att["first_tried"] += 1; continue
        att["first_tried"] += 1
        if len(sols1) > 30: att["capped_any"] = True; sols1 = sols1[:30]
        if not sols1: continue
        att["first_with_tables"] += 1
        for s1 in sols1:
            if att["solutions"] or time.time() > DEADLINE: break
            forb2 = forbidden | set(s1); assert len(forb2) == 200
            for nb2 in candidates(kept_nbs + [nb1]):
                if time.time() > DEADLINE: att["deadline_hit"] = True; break
                att["second_tried"] += 1
                try:
                    sols2, nodes2, _ = dlx_tables(nb2, forb2, cap=5, timeout=20)
                except subprocess.TimeoutExpired:
                    att["capped_any"] = True; continue
                if sols2:
                    nbs, tbs = kept_nbs + [nb1, nb2], kept_tbs + [s1, sols2[0]]
                    verify_config(nbs, tbs)
                    att["solutions"].append({"neighbours": nbs, "tables": tbs,
                                             "is_known_config": tuple(sorted(nbs)) in known})
                    break
            if att["solutions"]: break
        print("B rechoose", k, "tried", att["first_tried"], "with_tables", att["first_with_tables"],
              "second", att["second_tried"], "sols", len(att["solutions"]),
              "elapsed", round(time.time() - t0, 1), flush=True)
    att["exhaustive_within_caps"] = (att["first_tried"] == len(cands) and not att["capped_any"]
                                     and not att["deadline_hit"])
    out["attempts"].append(att); save()
    print("phaseB done rechoose", k, "solutions", len(att["solutions"]),
          "exhaustive_within_caps", att["exhaustive_within_caps"], flush=True)

save()
print(json.dumps({"zeros_dist": out["zeros_dist"],
                  "attempts": [{kk: vv for kk, vv in a.items() if kk not in ("per_candidate",)}
                               for a in out["attempts"]],
                  "runtime_s": out["runtime_s"]}, indent=1, default=str)[:3000])
print("DONE")
