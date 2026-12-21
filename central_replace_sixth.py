#!/usr/bin/env python3
"""Guided central+6 search: keep a compatible 5-choice, replace the 6th neighbour.

Lane A, 2026-12-21. For the greedy0 and seed835 tuples, every compatible
choice of 5 tables (all 6 omit-one subsets, 96 + 73 choices) is kept fixed
together with its 5 neighbours; then EVERY starter disjoint from the
central and those 5 neighbours (about 117 per subset, including the
original 6th neighbour as control) is tried as alternative 6th neighbour:
does its pair (central, alt) admit a table avoiding the 200 used triples?
Answered with enumerate.c (native build) cap 1 on the candidate rows
minus used triples. Calibration: plain pair cap1 0.098 s; proving the
known-impossible original 6th extension 0.011 s (133449 nodes).

Any table found is reverified from the definitions and checked disjoint
from the 5 kept tables and from all matchings. A negative result only
excludes extensions of these particular 5-choices by one neighbour; it
does not prove central+6 impossible in general.
"""
import itertools
import json
import multiprocessing as mp
import random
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
    EDGES17, OID, TIDX, candidates, orbit_key, verify_table)

EXE = str(HERE / "enumerate_native")
S = [set(m) for m in starters(17)]


def tuple_indices(name):
    if name == "greedy0":
        chosen = [0]
        for i, s in enumerate(S):
            if all(s.isdisjoint(S[j]) for j in chosen):
                chosen.append(i)
            if len(chosen) == 7:
                break
        return chosen
    idx = list(range(len(S)))
    random.Random(835).shuffle(idx)
    chosen = []
    for i in idx:
        if all(S[i].isdisjoint(S[j]) for j in chosen):
            chosen.append(i)
        if len(chosen) == 7:
            break
    return chosen


def all_choices(fams, idxs):
    masks = [[sum(1 << t for t in tb) for tb in fams[k]] for k in idxs]
    out = []

    def rec(k, used, acc):
        if k == len(idxs):
            out.append(list(acc))
            return
        for a, m in enumerate(masks[k]):
            if not m & used:
                rec(k + 1, used | m, acc + [a])
    rec(0, 0, [])
    return out


def try_alt(task):
    name, central_i, omit, choice_no, alt_i, used = task
    ma, mb = S[central_i], S[alt_i]
    cand = [t for t in candidates(ma, mb) if TIDX[t] not in used]
    col = {e: i for i, e in enumerate(sorted(set(EDGES17) - ma - mb))}
    lines = [str(len(cand))]
    for t in cand:
        lines.append(" ".join(map(str, [col[e] for e in
                                         itertools.combinations(t, 2)]
                                   + [120 + OID[orbit_key(t)]])))
    t0 = time.time()
    try:
        r = subprocess.run([EXE, "1"], input="\n".join(lines) + "\n",
                           capture_output=True, text=True, timeout=20)
    except subprocess.TimeoutExpired:
        return (name, omit, choice_no, alt_i, "timeout", None,
                round(time.time() - t0, 3))
    dt = round(time.time() - t0, 3)
    nodes = int(r.stderr.split()[0]) if r.stderr.split() else -1
    if not r.stdout.strip():
        return (name, omit, choice_no, alt_i, "none", nodes, dt)
    tris = [cand[int(j)] for j in r.stdout.split()]
    verify_table(ma, mb, tris)
    table = sorted(TIDX[t] for t in tris)
    assert not (set(table) & used)
    return (name, omit, choice_no, alt_i, "found", table, dt)


def main():
    tasks = []
    meta = {}
    for name in ("greedy0", "seed835"):
        chosen = tuple_indices(name)
        central_i, neigh = chosen[0], chosen[1:]
        fams = [json.load(open(HERE / f"central_{name}_tables{k}.json"))
                for k in range(6)]
        meta[name] = {"central": central_i, "neighbours": neigh,
                      "subsets": {}}
        for omit in range(6):
            keep = [k for k in range(6) if k != omit]
            choices = all_choices(fams, keep)
            base = [S[central_i]] + [S[neigh[k]] for k in keep]
            alts = [i for i, s in enumerate(S)
                    if all(s.isdisjoint(b) for b in base)]
            assert neigh[omit] in alts
            meta[name]["subsets"][omit] = {
                "choices": len(choices), "alternatives": len(alts),
                "choice_tables": choices}
            for cno, ch in enumerate(choices):
                used = set()
                for k, a in zip(keep, ch):
                    used.update(fams[k][a])
                assert len(used) == 200
                for alt_i in alts:
                    tasks.append((name, central_i, omit, cno, alt_i,
                                  frozenset(used)))
        print(name, "central", central_i, "neighbours", neigh,
              "choices", [meta[name]["subsets"][o]["choices"]
                          for o in range(6)],
              "alts", [meta[name]["subsets"][o]["alternatives"]
                       for o in range(6)], flush=True)
    print("total tasks", len(tasks), flush=True)
    t0 = time.time()
    results = []
    with mp.Pool(4) as pool:
        for n, res in enumerate(pool.imap_unordered(try_alt, tasks,
                                                    chunksize=16), 1):
            results.append(res)
            if res[4] == "found":
                print("FOUND", res, flush=True)
            if n % 2000 == 0:
                print(n, "/", len(tasks), round(time.time() - t0, 1), "s",
                      flush=True)
    elapsed = time.time() - t0
    found = [r for r in results if r[4] == "found"]
    timeouts = [r for r in results if r[4] == "timeout"]
    nodes = [r[5] for r in results if r[4] == "none"]
    out = {"elapsed_seconds": round(elapsed, 1), "tasks": len(tasks),
           "found": [list(r) for r in found],
           "timeouts": len(timeouts),
           "none_nodes_median": sorted(nodes)[len(nodes) // 2],
           "none_nodes_max": max(nodes),
           "meta": {k: {"central": v["central"],
                        "neighbours": v["neighbours"],
                        "subsets": {str(o): {"choices": s["choices"],
                                             "alternatives": s["alternatives"]}
                                    for o, s in v["subsets"].items()}}
                    for k, v in meta.items()}}
    (HERE / "central_replace_sixth.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in out if k != "meta"}, indent=1))


if __name__ == "__main__":
    main()
