#!/usr/bin/env python3
"""19:07 run: COUPLED SAT filter test (distinct from flat pairwise SAT discarded
earlier, from coupled MILP 18:47 and coupled exact-cover DLX 18:57). Same coupled
instance as 18:47 (choose 3 neighbours y[s,c] + 3 tables x[s,t] at once, every
constraint is sum<=1 or sum=1) encoded to CNF: at-least-one clause + sequential
counter (Sinz) at-most-one. Solver: local CaDiCaL 3.1.1, 90 s limit per case,
3 cases in parallel: sample0 (closed, no completion), sample12 (closed),
positive control (known completion asserted to satisfy every CNF clause before
solving). Filter only counts if it proves a closed case UNSAT fast while the
positive control is SAT. A timeout proves nothing."""
import importlib.util, json, subprocess, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
T0 = time.time()
spec = importlib.util.spec_from_file_location("m1847", HERE / "audit_20261222_1847.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def encode(kept_nbs, forbidden):
    cands, tris, A, lb, ub, nvar = m.build(kept_nbs, forbidden)
    clauses = []
    nxt = [nvar + 1]
    def amo(vs):  # sequential counter, vs are 1-based var ids
        if len(vs) <= 1: return
        if len(vs) == 2:
            clauses.append([-vs[0], -vs[1]]); return
        s = list(range(nxt[0], nxt[0] + len(vs) - 1)); nxt[0] += len(vs) - 1
        clauses.append([-vs[0], s[0]])
        clauses.append([-vs[-1], -s[-1]])
        for i in range(1, len(vs) - 1):
            clauses.append([-vs[i], s[i]])
            clauses.append([-s[i - 1], s[i]])
            clauses.append([-vs[i], -s[i - 1]])
    A = A.tocsr()
    for r in range(A.shape[0]):
        vs = [int(v) + 1 for v in A.indices[A.indptr[r]:A.indptr[r + 1]]]
        assert ub[r] == 1 and lb[r] in (0, 1)
        if lb[r] == 1:
            clauses.append(vs[:])
        amo(vs)
    return cands, tris, nvar, nxt[0] - 1, clauses

def solve_case(args):
    name, kept_nbs, forbidden, known, kept_tables = args
    t0 = time.time()
    cands, tris, nvar, totvar, clauses = encode(kept_nbs, forbidden)
    nt, nc = len(tris), len(cands)
    info = {"case": name, "kept": kept_nbs, "candidates": nc, "triples": nt,
            "vars": nvar, "aux_vars": totvar - nvar, "clauses": len(clauses)}
    if known is not None:  # known completion must satisfy every clause
        true_vars = set()
        for s, (nb, tb) in enumerate(known):
            true_vars.add(3 * nt + s * nc + cands.index(nb) + 1)
            for t in tb:
                true_vars.add(s * nt + tris.index(t) + 1)
        # aux vars free: check clauses over original vars only are not falsified
        bad = [cl for cl in clauses
               if all(abs(l) <= nvar for l in cl)
               and not any((l > 0) == (abs(l) in true_vars) for l in cl)]
        assert not bad, bad[:3]
        info["known_solution_satisfies_original_clauses"] = True
    cnf = HERE / f"audit_20261222_1907_{name}.cnf"
    with cnf.open("w") as f:
        f.write(f"p cnf {totvar} {len(clauses)}\n")
        for cl in clauses:
            f.write(" ".join(map(str, cl)) + " 0\n")
    try:
        r = subprocess.run([str(HERE / "cadical"), "-q", str(cnf)],
                           capture_output=True, text=True, timeout=90)
        out, rc = r.stdout, r.returncode
        info["timeout"] = False
    except subprocess.TimeoutExpired as e:
        out, rc = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""), None
        info["timeout"] = True
    info["returncode"] = rc
    info["wall_s"] = round(time.time() - t0, 2)
    if "s SATISFIABLE" in out:
        info["result"] = "SAT"
        model = set()
        for line in out.splitlines():
            if line.startswith("v "):
                model |= {int(x) for x in line[2:].split() if int(x) > 0}
        got = []
        for s in range(3):
            nb = [cands[j] for j in range(nc)
                  if 3 * nt + s * nc + j + 1 in model]
            tb = [tris[i] for i in range(nt) if s * nt + i + 1 in model]
            assert len(nb) == 1 and len(tb) == 40, (nb, len(tb))
            got.append((nb[0], tb))
        m.check_config(kept_nbs + [g[0] for g in got],
                       kept_tables + [g[1] for g in got])
        info["solution_neighbours"] = [g[0] for g in got]
        info["solution_verified"] = True
    elif "s UNSATISFIABLE" in out:
        info["result"] = "UNSAT"
    else:
        info["result"] = "UNKNOWN"
    print(name, json.dumps(info), flush=True)
    return info

def main():
    cases = []
    for idx in (0, 12):
        kept, forb = m.setup(idx)
        (k, alt), ov = m.sample[idx]
        kept_idx = [k] + [i for i, v in ov.items() if v == 0]
        kt = [list(alt)] + [m.tables[i] for i in kept_idx[1:]]
        cases.append((f"sample{idx}", kept, forb, None, kt))
    kept_pos = m.neigh[:3]
    forb_pos = set().union(*[set(t) for t in m.tables[:3]])
    known = list(zip(m.neigh[3:], m.tables[3:]))
    cases.append(("positive", kept_pos, forb_pos, known, m.tables[:3]))
    with ThreadPoolExecutor(3) as ex:
        results = list(ex.map(solve_case, cases))
    out = {"results": results, "runtime_s": round(time.time() - T0, 2)}
    (HERE / "audit_20261222_1907.json").write_text(json.dumps(out, indent=1))
    print("DONE", out["runtime_s"], flush=True)

if __name__ == "__main__":
    main()
