#!/usr/bin/env python3
"""18:57 run: JOINT exact-cover filter (distinct from per-candidate DLX,
its reorderings, flat pairwise SAT and flat/global MILP, all discarded).
One Algorithm X instance chooses the 3 new neighbours AND their 3 tables
at once. Primary columns (exactly once): per slot s, each non-central
edge e (128) covered by a triple of slot s xor contained in slot s's
neighbour; per slot, each triple-orbit (40); per slot, one neighbour.
Secondary columns (at most once): triple identity (tables disjoint) and
neighbour-edge (new matchings pairwise disjoint). Rows: (s,triple)
covers 3 edge cols + orbit col + triple-identity; (s,candidate) covers
its 8 edge cols + slot col + its 8 neighbour-edge cols.
Cases: sample0 and sample12 (closed exhaustively, no completion) and
positive control (kept = first 3 cfg3 neighbours/tables; known
completion asserted to be an exact cover of the built instance before
searching). Node cap 1M (18:57b rerun after 20M attempt timed out at 280s with no case finished) per case, 3 in parallel. A capped case is
unknown and proves nothing; the filter only counts if closed cases are
proved infeasible within the cap while the positive control is solved.
Any solution found is reverified from definitions (check_config)."""
import importlib.util, json, subprocess, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("base", HERE / "audit_20261222_1847.py")
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
S, CENTRAL = base.S, base.CENTRAL
BIN = HERE / "audit_20261222_1857_dlx"
T0 = time.time()
NODECAP = 1_000_000
EDGES = base.EDGES; EIDX = base.EIDX  # 128 non-central edges

def build(kept_nbs, forbidden):
    cands = base.candidates_for(kept_nbs)
    tris = [t for t in range(len(base.TRIPLES)) if t not in forbidden
            and not any(e in base.CENTRAL_EDGES for e in base.TRI_EDGES[t])]
    tidx = {t: i for i, t in enumerate(tris)}
    # primary: slot-edge s*128+EIDX[e] | slot-orbit 384+s*40+o | slot 504+s
    # secondary (offset 507): triple identity tidx[t] | neighbour-edge nt+EIDX[e]
    nprimary = 507
    nsecondary = len(tris) + 128
    rows = []  # (row_id, [cols])
    for s in range(3):
        for t in tris:
            cols = [s * 128 + EIDX[e] for e in base.TRI_EDGES[t]]
            cols.append(384 + s * 40 + base.TRI_ORBIT[t])
            cols.append(nprimary + tidx[t])
            rows.append((s * 10000 + t, cols))
        for c in cands:
            cols = [s * 128 + EIDX[e] for e in S[c]]
            cols.append(504 + s)
            cols += [nprimary + len(tris) + EIDX[e] for e in S[c]]
            rows.append((100000 + s * 10000 + c, cols))
    return cands, tris, nprimary, nsecondary, rows

def assert_exact_cover(rows, nprimary, chosen_ids):
    by_id = dict(rows)
    cnt = Counter(col for rid in chosen_ids for col in by_id[rid])
    assert all(cnt[c] == 1 for c in range(nprimary)), "primary not exact"
    assert all(v <= 1 for c, v in cnt.items() if c >= nprimary), "secondary clash"

def run_case(args):
    name, kept_nbs, kept_tbs, forbidden, known = args
    t0 = time.time()
    cands, tris, nprimary, nsecondary, rows = build(kept_nbs, forbidden)
    info = {"case": name, "kept": kept_nbs, "candidates": len(cands),
            "triples": len(tris), "rows": len(rows),
            "nprimary": nprimary, "nsecondary": nsecondary,
            "nodecap": NODECAP}
    if known is not None:
        chosen = []
        for s, (nb, tb) in enumerate(known):
            chosen.append(100000 + s * 10000 + nb)
            chosen += [s * 10000 + t for t in tb]
        assert_exact_cover(rows, nprimary, chosen)
        info["known_solution_is_exact_cover"] = True
    lines = ["1", f"{nprimary} {nsecondary} {len(rows)} 1 {NODECAP}"]
    lines += [f"{rid} {len(cols)} " + " ".join(map(str, cols))
              for rid, cols in rows]
    p = subprocess.run([str(BIN)], input="\n".join(lines),
                       capture_output=True, text=True, timeout=300)
    assert p.returncode == 0, p.stderr
    out = [l for l in p.stdout.splitlines() if l.strip()]
    head = out[0].split(); assert head[0] == "RESULT"
    found, nodes, capped = int(head[1]), int(head[2]), bool(int(head[3]))
    info.update({"found": found, "nodes": nodes, "capped": capped,
                 "wall_s": round(time.time() - t0, 2)})
    if found:
        sol = list(map(int, out[1].split()))
        assert_exact_cover(rows, nprimary, sol)
        got = []
        for s in range(3):
            nb = [r - 100000 - s * 10000 for r in sol
                  if 100000 + s * 10000 <= r < 100000 + (s + 1) * 10000]
            tb = sorted(r - s * 10000 for r in sol
                        if s * 10000 <= r < (s + 1) * 10000)
            assert len(nb) == 1 and len(tb) == 40, (s, nb, len(tb))
            got.append((nb[0], tb))
        base.check_config(kept_nbs + [g[0] for g in got],
                          kept_tbs + [g[1] for g in got])
        info["solution_neighbours"] = [g[0] for g in got]
        info["solution_verified"] = True
    print(name, json.dumps(info), flush=True)
    return info

def kept_tables_for(idx):
    (k, alt), ov = base.sample[idx]
    kept_idx = [k] + [i for i, v in ov.items() if v == 0]
    return [list(alt)] + [base.tables[i] for i in kept_idx[1:]]

cases = []
for idx in (0, 12):
    kept, forb = base.setup(idx)
    cases.append((f"sample{idx}", kept, kept_tables_for(idx), forb, None))
kept_pos = base.neigh[:3]
forb_pos = set().union(*[set(t) for t in base.tables[:3]])
known = list(zip(base.neigh[3:], base.tables[3:]))
cases.append(("positive", kept_pos, base.tables[:3], forb_pos, known))

with ThreadPoolExecutor(max_workers=3) as ex:
    results = list(ex.map(run_case, cases))
out = {"results": results, "runtime_s": round(time.time() - T0, 2)}
(HERE / "audit_20261222_1857b.json").write_text(json.dumps(out, indent=1))
print("DONE", out["runtime_s"], flush=True)
