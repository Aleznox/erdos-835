#!/usr/bin/env python3
"""18:47 filler measurement (not a sweep): stratified cost probe of the four
remaining pool-361 alternatives 26/46/65/99. 16 first-slot candidates each
(indices 0,24,...,360 of the omitted-first ordering), cap 6M nodes, own DLX
(same source sha256 as the verified 18:37b DLX). Control: sample0 cand7.
Tables reverified from definitions. Estimates only; capped = unknown."""
import importlib.util, json, subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("base", HERE / "audit_20261222_1847.py")
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
S, CENTRAL = base.S, base.CENTRAL
BIN = HERE / "audit_20261222_1847_dlx"
T0 = time.time()

def rows_for(nb, forb):
    blocked = S[CENTRAL] | S[nb]
    target = sorted(base.ALL_EDGES - blocked)
    eidx = {e: i for i, e in enumerate(target)}
    return [(tid, [eidx[e] for e in base.TRI_EDGES[tid]] + [120 + base.TRI_ORBIT[tid]])
            for tid in range(len(base.TRIPLES))
            if tid not in forb
            and not any(e in blocked for e in base.TRI_EDGES[tid])]

def run_batch(tasks, maxsol=1, nodecap=6_000_000):
    lines = [str(len(tasks))]
    for nb, forb in tasks:
        rows = rows_for(nb, forb)
        lines.append(f"160 {len(rows)} {maxsol} {nodecap}")
        lines += [f"{tid} 4 " + " ".join(map(str, c)) for tid, c in rows]
    p = subprocess.run([str(BIN)], input="\n".join(lines),
                       capture_output=True, text=True, timeout=600)
    assert p.returncode == 0, p.stderr
    out, pos, results = [l for l in p.stdout.splitlines() if l.strip()], 0, []
    for nb, forb in tasks:
        head = out[pos].split(); pos += 1
        assert head[0] == "RESULT"
        found, nodes, capped = int(head[1]), int(head[2]), bool(int(head[3]))
        sols = []
        for _ in range(min(found, 64)):
            sol = sorted(map(int, out[pos].split())); pos += 1
            base.check_table(sol, nb, forb); sols.append(sol)
        results.append({"neighbour": nb, "found": found, "nodes": nodes,
                        "capped": capped, "tables": sols})
    assert pos == len(out)
    return results

def run_parallel(tasks, workers=4):
    groups = [tasks[i::workers] for i in range(workers) if tasks[i::workers]]
    start = time.time()
    with ThreadPoolExecutor(max_workers=workers) as ex:
        parts = list(ex.map(run_batch, groups))
    by = {r["neighbour"]: r for part in parts for r in part}
    return [by[nb] for nb, _ in tasks], round(time.time() - start, 2)

kept0, forb0 = base.setup(0)
ctrl, _ = run_parallel([(7, forb0)])
# maxsol=1 here; control candidate has exactly 1 table (known), nodes may differ
# from the maxsol=8 enumeration, so only assert a table was found and verified.
assert ctrl[0]["found"] == 1 and not ctrl[0]["capped"]
print("control sample0 cand7: 1 table found+verified, nodes", ctrl[0]["nodes"], flush=True)

out = {"control_nodes_maxsol1": ctrl[0]["nodes"], "alternatives": {}}
for idx in (26, 46, 65, 99):
    kept, forb = base.setup(idx)
    (k, alt), ov = base.sample[idx]
    omitted = [base.neigh[i] for i, v in ov.items() if v > 0]
    cands = base.candidates_for(kept)
    cands.sort(key=lambda nb: (nb not in omitted, nb))
    assert len(cands) == 361, (idx, len(cands))
    probe_idx = list(range(0, 361, 24))
    chunk = [cands[i] for i in probe_idx]
    res, wall = run_parallel([(nb, forb) for nb in chunk])
    for i, r in zip(probe_idx, res):
        r["candidate_index"] = i
    w = [r["neighbour"] for r in res if r["found"] > 0]
    e = [r["neighbour"] for r in res if r["found"] == 0 and not r["capped"]]
    c = [r["neighbour"] for r in res if r["capped"]]
    nodes = sum(r["nodes"] for r in res)
    est_full = round(nodes / len(chunk) * 361 / 1e6, 1)
    print(f"alt{idx} kept={kept} probe16 with_table={w} empty={len(e)} "
          f"capped={c} nodes={nodes} wall={wall} est_first_slot_Mnodes={est_full}",
          flush=True)
    out["alternatives"][str(idx)] = {
        "kept": kept, "omitted": omitted, "pool": len(cands),
        "probe_indices": probe_idx, "results": res, "with_table": w,
        "proved_empty": e, "capped_unknown": c, "nodes": nodes,
        "wall_s": wall, "est_first_slot_mnodes": est_full}
out["runtime_s"] = round(time.time() - T0, 2)
(HERE / "audit_20261222_1847_probe.json").write_text(json.dumps(out, indent=1))
print("DONE", out["runtime_s"], flush=True)
