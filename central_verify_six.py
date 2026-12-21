#!/usr/bin/env python3
"""Independent verification of the 4 compatible central+6 configurations
found by central_replace_sixth.py, plus a cheap 7th-neighbour extension test.

Reconstructs each 5-choice deterministically (same enumeration order),
rebuilds the full neighbour list and 6 tables, and checks from the
definitions: matchings pairwise edge-disjoint, each table covers exactly
the 120 edges outside central+neighbour with one triple per orbit, and
the 6 tables are pairwise triple-disjoint (240 distinct triples).
Then tries every starter disjoint from central+6 neighbours as a 7th
neighbour via enumerate.c cap 1 avoiding the 240 used triples.
"""
import itertools
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE  # repository root (scripts live there)
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))
from starters import starters  # noqa: E402
from central_neighbors import (  # noqa: E402
    EDGES17, OID, TIDX, TRIPLES, candidates, orbit_key, verify_table)
from central_replace_sixth import all_choices, tuple_indices  # noqa: E402

EXE = str(HERE / "enumerate_native")
S = [set(m) for m in starters(17)]


def try_seventh(central_i, alt_i, used):
    ma, mb = S[central_i], S[alt_i]
    cand = [t for t in candidates(ma, mb) if TIDX[t] not in used]
    col = {e: i for i, e in enumerate(sorted(set(EDGES17) - ma - mb))}
    lines = [str(len(cand))]
    for t in cand:
        lines.append(" ".join(map(str, [col[e] for e in
                                         itertools.combinations(t, 2)]
                                   + [120 + OID[orbit_key(t)]])))
    r = subprocess.run([EXE, "1"], input="\n".join(lines) + "\n",
                       capture_output=True, text=True, timeout=20)
    if not r.stdout.strip():
        return None, int(r.stderr.split()[0])
    tris = [cand[int(j)] for j in r.stdout.split()]
    verify_table(ma, mb, tris)
    table = sorted(TIDX[t] for t in tris)
    assert not (set(table) & used)
    return table, int(r.stderr.split()[0])


def main():
    data = json.load(open(HERE / "central_replace_sixth.json"))
    configs = []
    for name, omit, cno, alt_i, status, table, _dt in data["found"]:
        assert status == "found"
        chosen = tuple_indices(name)
        central_i, neigh = chosen[0], chosen[1:]
        keep = [k for k in range(6) if k != omit]
        fams = [json.load(open(HERE / f"central_{name}_tables{k}.json"))
                for k in range(6)]
        choice = all_choices(fams, keep)[cno]
        neighbours = [neigh[k] for k in keep] + [alt_i]
        tables = [fams[k][a] for k, a in zip(keep, choice)] + [table]
        # verify from definitions
        matchings = [S[central_i]] + [S[i] for i in neighbours]
        for a, b in itertools.combinations(matchings, 2):
            assert a.isdisjoint(b), "matchings not disjoint"
        used = set()
        for nb_i, tb in zip(neighbours, tables):
            verify_table(S[central_i], S[nb_i], [TRIPLES[t] for t in tb])
            assert not (used & set(tb)), "tables not disjoint"
            used.update(tb)
        assert len(used) == 240
        alts7 = [i for i, s in enumerate(S)
                 if all(s.isdisjoint(m) for m in matchings)]
        t0 = time.time()
        seventh = []
        max_nodes = 0
        for a7 in alts7:
            tb7, nodes = try_seventh(central_i, a7, used)
            max_nodes = max(max_nodes, nodes)
            if tb7 is not None:
                seventh.append({"neighbour": a7, "table": tb7})
        cfg = {"source_tuple": name, "omit": omit, "choice_no": cno,
               "central": central_i, "neighbours": neighbours,
               "tables": tables, "verified": True,
               "seventh_alternatives": len(alts7),
               "seventh_found": seventh,
               "seventh_max_nodes": max_nodes,
               "seventh_seconds": round(time.time() - t0, 2)}
        configs.append(cfg)
        print(name, "omit", omit, "choice", cno, "central", central_i,
              "neighbours", neighbours, "VERIFIED central+6;",
              "7th alternatives", len(alts7), "found", len(seventh),
              flush=True)
    (HERE / "central_six_configs.json").write_text(
        json.dumps(configs, indent=1))
    print("configs verified:", len(configs))


if __name__ == "__main__":
    main()
