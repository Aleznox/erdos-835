#!/usr/bin/env python3
"""13:27 run: sample4 (setup(4)) first slot indices 0-95 cap5M in batches of 32, complete branches, own fresh DLX.
Control: sample 0 candidate 7 exactly 1 table. Branches completed exhaustively (2nd/3rd slots); capped = unknown.
Every table reverified from definitions."""
import json, subprocess, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIN = HERE / "audit_20261222_1627_dlx"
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

# Rank remaining alternatives 5..101 by first-slot candidate pool size (cheap, exact count).
# Also record overlap sum; validate pools for closed samples 0..4 against checkpoint totals if known.
rows=[]
for idx in range(102):
    k,ov,kept,tbs,forb,omit = setup(idx)
    c = candidates_for(kept)
    rows.append({"idx":idx,"rechoose":k,"neighbour":neigh[k],"overlap":ov,"kept":kept,"omitted":omit,"pool":len(c),"overlap_sum":sum(ov.values())})
    print(idx, "pool", len(c), "rechoose", k, "kept", kept, "omit", omit, "ovsum", sum(ov.values()))
rem=[r for r in rows if r["idx"]>=5]
rem_sorted=sorted(rem,key=lambda r:(r["pool"],r["overlap_sum"],r["idx"]))
print("REMAINING",len(rem),"pool_min",rem_sorted[0],"pool_max",max(r["pool"] for r in rem))
print("SMALLEST10",[(r["idx"],r["pool"],r["overlap_sum"]) for r in rem_sorted[:10]])
print("CLOSED_POOLS",[(r["idx"],r["pool"]) for r in rows[:5]])
json.dump({"rows":rows,"smallest10":rem_sorted[:10]},open(HERE/"audit_20261222_1657_rank.json","w"),indent=1)
