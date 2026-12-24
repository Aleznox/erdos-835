#!/usr/bin/env python3
"""Erdos #835 (k=16): complete enumeration of the "big move" alternatives
of one central+6 configuration (cfg3). Self-contained exact check:
Python 3 standard library plus a C compiler (the exact-cover search
itself is the small C solver dlx_fresh.c shipped next to this script,
compiled by this script; see below).

Claim checked (and nothing more): for the explicit central+6 configuration
cfg3 embedded below (central starter 1121, neighbours
[2283, 926, 3592, 2877, 3176, 678] in the deterministic starter indexing
re-derived below), consider the 60 tasks obtained by choosing one neighbour
whose table is re-chosen (6 choices), releasing three of the other five
neighbours (10 choices), and keeping the remaining two neighbours' tables
fixed.  In each task, enumerate *all* tables for the re-chosen neighbour
that are compatible with the two fixed tables.  The original table is
always among them (positive control, together with one explicitly embedded
known alternative table that must be rediscovered); the other tables are
the alternatives.  Result: 120 alternative tables counted with multiplicity
across the 60 tasks, 107 distinct alternative tables, 55 of the 60 tasks
have at least one alternative, and the numbers of alternatives per
re-chosen neighbour (positions 0..5) are [21, 26, 10, 23, 16, 24], so
neighbour position 2 (starter 3592) is the most rigid, with 10.

This does not resolve Erdos #835, does not prove that a central+7
configuration is impossible, and says nothing about completing any of
these alternative tables to a new central+6 configuration.

Definitions (cyclic model, p=17): a starter is a perfect matching of the
nonzero residues mod 17 using each circular distance 1..8 exactly once;
starters are enumerated in the deterministic order generated below
(3857 of them) and referred to by index.  A table for a pair
(central, neighbour) is a set of 40 triples on Z/17 whose 120 edges are
exactly the edges in neither starter, containing exactly one triple from
each of the 40 translation orbits of triples.  A central+6 configuration
is a central starter, six pairwise edge-disjoint neighbour starters (also
disjoint from the central), and one table per neighbour, the six tables
pairwise triple-disjoint.  Triples are indexed by their position in
itertools.combinations(range(17), 3).

Method: cfg3 is verified from these definitions.  Each task is an exact
cover problem (120 edge columns + 40 orbit columns; one row per admissible
triple not used by the two fixed tables), enumerated exhaustively by
Algorithm X (dancing links): branch on an uncovered column with the
fewest remaining candidate rows; the heuristic only orders the search,
every candidate row for the chosen column is tried, and a column with
no candidate left prunes the branch.  No caps are reached (the solver's
solution cap is set far above the counts found and this script checks
that it was not hit), no timeouts, no case-skipping heuristics.

The search runs in C because the 60 tasks total about 1.66 billion
search nodes: too slow in pure Python (roughly an hour with 4 workers)
but minutes in C.  This script compiles the shipped solver source
dlx_fresh.c -- the same solver that produced the original enumeration
of this move in the project repository, with only input bounds checks
added -- with `cc -O2` (override the compiler with the CC environment
variable) into a temporary directory, feeds each task's exact-cover
instance to it, and parses the solutions it prints.  Nothing is taken
on trust from the C code except completeness of the enumeration, which
is the auditable Algorithm X in dlx_fresh.c: every table it returns is
re-verified here in Python directly from the definitions above, the
original table must reappear in every task, one embedded known
alternative must be rediscovered, and the total node count must match
the original enumeration exactly (1,658,625,991 nodes).  The 60
independent tasks run in parallel (--jobs, default up to 4); the
result is identical for any number of workers.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from itertools import combinations
from pathlib import Path

P = 17


def starters():
    out = []

    def rec(free, used_d, chosen):
        if not free:
            out.append(frozenset(chosen))
            return
        x = min(free)
        for y in sorted(free - {x}):
            d = min((y - x) % P, (x - y) % P)
            if d not in used_d:
                rec(free - {x, y}, used_d | {d}, chosen + [(x, y)])

    rec(set(range(1, P)), set(), [])
    return out


S = starters()
assert len(S) == 3857
TRIPLES = list(combinations(range(P), 3))            # 680 triples, indexed
EDGES = frozenset(combinations(range(P), 2))         # 136 edges
TRI_EDGES = [tuple(combinations(t, 2)) for t in TRIPLES]


def orbit_of(t):
    return min(tuple(sorted((x - a) % P for x in t)) for a in t)


ORBITS = sorted({orbit_of(t) for t in TRIPLES})
assert len(ORBITS) == 40
OIDX = {o: i for i, o in enumerate(ORBITS)}
TRI_ORBIT = [OIDX[orbit_of(t)] for t in TRIPLES]

# cfg3: (central, neighbours, tables); tables are lists of triple indices.
CENTRAL = 1121
NEIGHBOURS = [2283, 926, 3592, 2877, 3176, 678]
TABLES = [
    [7, 26, 40, 53, 54, 79, 88, 99, 124, 135, 156, 192, 206, 224, 234, 256,
     265, 287, 293, 322, 346, 359, 387, 411, 415, 434, 443, 477, 487, 501,
     513, 523, 524, 540, 571, 578, 611, 634, 662, 676],
    [12, 19, 41, 47, 59, 73, 87, 95, 126, 142, 155, 187, 190, 214, 232, 241,
     257, 270, 313, 325, 330, 345, 351, 416, 445, 459, 465, 476, 493, 498,
     515, 536, 539, 589, 597, 618, 637, 650, 658, 665],
    [3, 27, 35, 44, 69, 84, 113, 114, 128, 137, 154, 196, 200, 207, 225, 253,
     262, 279, 306, 328, 362, 383, 391, 413, 432, 446, 458, 475, 484, 495,
     503, 521, 534, 544, 561, 588, 609, 632, 644, 655],
    [5, 28, 29, 56, 70, 92, 107, 115, 129, 145, 151, 167, 191, 209, 229, 247,
     263, 278, 302, 335, 342, 355, 379, 405, 431, 441, 452, 468, 472, 488,
     508, 528, 549, 574, 586, 598, 606, 639, 648, 679],
    [9, 16, 32, 64, 71, 89, 97, 100, 120, 158, 163, 185, 189, 217, 255, 261,
     292, 309, 311, 326, 334, 360, 378, 388, 410, 421, 425, 433, 462, 483,
     512, 531, 542, 548, 563, 568, 595, 635, 646, 668],
    [6, 23, 37, 43, 61, 76, 103, 118, 131, 140, 169, 184, 202, 211, 227, 249,
     259, 271, 290, 324, 329, 381, 393, 417, 427, 436, 448, 464, 479, 497,
     522, 529, 535, 553, 590, 605, 613, 629, 645, 671],
]

# Positive control: a known alternative table for the task
# rechoose=0, omit=(1, 2, 3), fixed=(4,  5).  It is verified from the
# definitions before the enumeration and must be rediscovered by it.
KNOWN_ALTERNATIVE = [10, 28, 39, 46, 58, 66, 82, 106, 124, 146, 155, 162,
                     190, 222, 234, 250, 285, 293, 301, 321, 337, 343, 361,
                     405, 426, 452, 458, 475, 502, 508, 538, 540, 554, 567,
                     570, 578, 599, 624, 655, 669]


def check_table(tb, central, nb, forbidden):
    assert len(tb) == 40 and len(set(tb)) == 40
    assert not (set(tb) & set(forbidden))
    assert Counter(e for i in tb for e in TRI_EDGES[i]) == \
        Counter(EDGES - S[central] - S[nb])
    assert Counter(TRI_ORBIT[i] for i in tb) == Counter(range(40))


def check_config():
    for a, b in combinations([S[CENTRAL]] + [S[i] for i in NEIGHBOURS], 2):
        assert a.isdisjoint(b), "starters not pairwise edge-disjoint"
    used = set()
    for nb, tb in zip(NEIGHBOURS, TABLES):
        check_table(tb, CENTRAL, nb, used)
        used |= set(tb)
    assert len(used) == 240


SOLVER_CAP = 1000000  # far above any count found; checked not to be hit


def compile_solver(tmpdir):
    """Compile the shipped dlx_fresh.c with cc -O2 into tmpdir."""
    src = Path(__file__).resolve().parent / "dlx_fresh.c"
    assert src.is_file(), f"solver source not found next to script: {src}"
    cc = os.environ.get("CC") or shutil.which("cc") or shutil.which("gcc") \
        or shutil.which("clang")
    assert cc, "no C compiler found (looked for $CC, cc, gcc, clang)"
    exe = str(Path(tmpdir) / "dlx_fresh")
    cmd = [cc, "-O2", "-std=c99", "-Wall", "-Wextra", "-o", exe, str(src)]
    print("compiling exact-cover solver:", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)
    return exe


def solve_with_c(exe, rows):
    """All exact covers of the 160 columns by the given rows, enumerated
    by the C solver.  Returns (solutions, nodes) with solutions as sorted
    lists of triple indices.  Asserts the solver ran cleanly, that its
    reported solution count matches its output, and that its solution
    cap was not reached (so the enumeration was exhaustive)."""
    inp = [f"160 {len(rows)} {SOLVER_CAP}"]
    inp += [f"{tid} {len(cs)} " + " ".join(map(str, cs)) for tid, cs in rows]
    p = subprocess.run([exe], input="\n".join(inp),
                       capture_output=True, text=True)
    assert p.returncode == 0, f"solver failed: {p.stderr}"
    parts = p.stderr.split()
    assert len(parts) == 4 and parts[0] == "nodes" and parts[2] == "solutions", \
        f"unexpected solver stderr: {p.stderr!r}"
    nodes, nsol = int(parts[1]), int(parts[3])
    solutions = [sorted(map(int, line.split()))
                 for line in p.stdout.splitlines() if line.strip()]
    assert len(solutions) == nsol, "solver solution count mismatch"
    assert nsol < SOLVER_CAP, "solver cap reached: enumeration not exhaustive"
    return solutions, nodes


def task_rows(k, fixed):
    """Exact-cover rows for re-choosing neighbour k's table while the
    tables of the neighbours in `fixed` are kept.  Returns (rows, forbidden)
    with rows = list of (triple index, [columns])."""
    forbidden = set()
    for i in fixed:
        forbidden.update(TABLES[i])
    blocked = S[CENTRAL] | S[NEIGHBOURS[k]]
    target = sorted(EDGES - blocked)
    assert len(target) == 120
    eidx = {e: i for i, e in enumerate(target)}
    rows = []
    for tid in range(680):
        if tid in forbidden:
            continue
        es = TRI_EDGES[tid]
        if any(e in blocked for e in es):
            continue
        rows.append((tid, [eidx[e] for e in es] + [120 + TRI_ORBIT[tid]]))
    return rows, forbidden


def run_task(exe, task):
    k, omit, fixed = task
    rows, forbidden = task_rows(k, fixed)
    solutions, nodes = solve_with_c(exe, rows)
    for sol in solutions:
        check_table(sol, CENTRAL, NEIGHBOURS[k], forbidden)
    original = sorted(TABLES[k])
    alternatives = [s for s in solutions if s != original]
    return {
        "rechoose": k,
        "omit": list(omit),
        "fixed": list(fixed),
        "candidate_rows": len(rows),
        "tables_found": len(solutions),
        "original_present": original in solutions,
        "alternatives": alternatives,
        "nodes": nodes,
    }


def all_tasks():
    tasks = []
    for k in range(6):
        others = [i for i in range(6) if i != k]
        for omit in combinations(others, 3):
            fixed = tuple(i for i in others if i not in omit)
            tasks.append((k, omit, fixed))
    return tasks


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--jobs", type=int,
                    default=min(4, os.cpu_count() or 1),
                    help="parallel solver processes (default: up to 4; "
                         "use --jobs 1 for a serial run)")
    args = ap.parse_args()
    t0 = time.time()
    print("starters re-derived:", len(S))
    check_config()
    print(f"cfg3 verified from the definitions: central {CENTRAL}, "
          f"neighbours {NEIGHBOURS}")
    # Positive control, part 1: the known alternative really is a table
    # for neighbour 0 compatible with the fixed tables 4 and 5.
    _, forbidden = task_rows(0, (4, 5))
    check_table(KNOWN_ALTERNATIVE, CENTRAL, NEIGHBOURS[0], forbidden)
    assert KNOWN_ALTERNATIVE != sorted(TABLES[0])
    print("positive control: known alternative table for rechoose=0, "
          "fixed=(4, 5) verified from the definitions; "
          "the enumeration below must rediscover it")

    tasks = all_tasks()
    assert len(tasks) == 60
    print(f"enumerating all tables in the 60 tasks with the C solver "
          f"({args.jobs} parallel process(es)) ...", flush=True)
    with tempfile.TemporaryDirectory(prefix="bigmove-cfg3-") as tmpdir:
        exe = compile_solver(tmpdir)
        if args.jobs > 1:
            results = []
            with ThreadPoolExecutor(max_workers=args.jobs) as pool:
                futs = [pool.submit(run_task, exe, t) for t in tasks]
                for fut in as_completed(futs):
                    results.append(fut.result())
                    print(f"  {len(results)}/60 tasks done "
                          f"({time.time() - t0:.0f} s elapsed)", flush=True)
        else:
            results = [run_task(exe, t) for t in tasks]
    results.sort(key=lambda r: (r["rechoose"], r["omit"]))

    for r in results:
        print(f"task rechoose={r['rechoose']} omit={r['omit']} "
              f"fixed={r['fixed']}: tables {r['tables_found']} "
              f"(alternatives {len(r['alternatives'])}), "
              f"original present {r['original_present']}, "
              f"search nodes {r['nodes']}", flush=True)

    total_alt = sum(len(r["alternatives"]) for r in results)
    distinct = {tuple(a) for r in results for a in r["alternatives"]}
    tasks_with = sum(1 for r in results if r["alternatives"])
    per_rechoose = [sum(len(r["alternatives"]) for r in results
                         if r["rechoose"] == k) for k in range(6)]
    distinct_per = [len({tuple(a) for r in results if r["rechoose"] == k
                          for a in r["alternatives"]}) for k in range(6)]
    all_originals = all(r["original_present"] for r in results)
    rediscovered = any(KNOWN_ALTERNATIVE in r["alternatives"]
                       for r in results
                       if r["rechoose"] == 0 and r["fixed"] == [4, 5])
    total_nodes = sum(r["nodes"] for r in results)
    dt = time.time() - t0
    print(f"TOTAL: {len(results)}/60 tasks, {total_alt} alternative tables "
          f"with multiplicity, {len(distinct)} distinct, "
          f"{tasks_with}/60 tasks with an alternative")
    print(f"alternatives per re-chosen neighbour: {per_rechoose} "
          f"(distinct per neighbour: {distinct_per}); "
          f"most rigid neighbour position "
          f"{per_rechoose.index(min(per_rechoose))} "
          f"with {min(per_rechoose)} alternatives")
    print(f"original table present in every task: {all_originals}; "
          f"known alternative rediscovered: {rediscovered}; "
          f"total search nodes {total_nodes}; runtime {dt:.1f} s")
    # Total node count of the original enumeration (2026-12-21,
    # central_bigmove_cfg3_chunk0/1.json): the deterministic search must
    # reproduce it exactly.
    ok = (len(results) == 60 and total_alt == 120 and len(distinct) == 107
          and tasks_with == 55 and per_rechoose == [21, 26, 10, 23, 16, 24]
          and distinct_per == [21, 26, 10, 19, 16, 15]
          and all_originals and rediscovered
          and total_nodes == 1658625991)
    if ok:
        print("PASS: releasing 3 neighbours and re-choosing 1 table in cfg3 "
              "gives exactly 120 alternative tables (107 distinct) over "
              "the 60 tasks; neighbour position 2 is the most rigid.")
        return 0
    print("FAIL: unexpected result (see counts above).")
    return 1


if __name__ == "__main__":
    sys.exit(main())
