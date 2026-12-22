"""Seven-block lane-B verification in resumable chunks (own driver).

Reuses the repository enumerator moment_five_block_consistency.py from
laneB_integral/ (byte-identical to main 3e1bdc4, sha256 checked) under
Alejandro's express authorization of 2026-12-22 15:18 CET.  Unlike the
integral run, which timed out in the seven-block stage with no partial
output, this driver processes the 662 outside-star cases in chunks and
appends one JSON line per case (exact rational certificate included) to
a checkpoint file, so later runs resume where earlier ones stopped.

Speedups vs. main(): face-restriction column lists are precomputed once
instead of 525x877 restrict_partition calls per case, and local_law is
cached by membership type.  Equivalence of the precomputed rows with the
naive construction is asserted on the first case of every chunk.
"""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
LANE_B = os.path.join(HERE, "laneB_integral")
os.chdir(LANE_B)  # verify4.py opens quad16.pkl / seed16.txt relatively
sys.path.insert(0, LANE_B)

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix

import moment_five_block_consistency as M

# quad.triple needs setup(16) first (integral run got it via
# moment_swap_clique.main()); fork workers inherit the globals.
M.Q.setup(16)

COLUMNS = list(M.set_partitions(range(7)))
assert len(COLUMNS) == 877
FACES = list(combinations(range(7), 4))
# FACE_ROWS[face][face_partition] = tuple of column indices restricting to it
FACE_ROWS = []
for face in FACES:
    rows = {}
    for j, partition in enumerate(COLUMNS):
        rows.setdefault(M.restrict_partition(partition, face), []).append(j)
    FACE_ROWS.append({k: tuple(v) for k, v in rows.items()})


@lru_cache(maxsize=None)
def law_cached(t):
    return M.local_law(t)


def build_equations(blocks):
    equations = [None]
    rhs = [F(1)]
    for face, rows in zip(FACES, FACE_ROWS):
        law = law_cached(M.membership_type([blocks[i] for i in face]))
        for face_partition, target in law.items():
            equations.append(rows[face_partition])
            rhs.append(target)
    assert len(rhs) == 526
    return equations, rhs


def check_naive_equivalence(blocks, equations):
    """Assert precomputed rows equal main()'s naive construction (sample)."""
    naive = [None]
    for face in FACES:
        law = M.local_law(M.membership_type([blocks[i] for i in face]))
        for face_partition in law:
            naive.append(tuple(
                j for j, partition in enumerate(COLUMNS)
                if M.restrict_partition(partition, face) == face_partition))
    assert naive == equations


def solve_case(task):
    index, family, four_edges, blocks = task
    start = time.time()
    equations, rhs = build_equations(blocks)
    A = lil_matrix((len(equations), len(COLUMNS)), dtype=float)
    A[0, :] = 1.0
    for i, cols in enumerate(equations[1:], 1):
        A[i, list(cols)] = 1.0
    A = A.tocsr()
    b = np.array([float(x) for x in rhs])
    result = linprog(np.zeros(len(COLUMNS)), A_eq=A, b_eq=b,
                     bounds=(0, None), method="highs")
    if not result.success:
        separator = linprog(
            np.zeros(len(rhs)), A_ub=-A.T, b_ub=np.zeros(len(COLUMNS)),
            A_eq=np.array([b]), b_eq=np.array([-1.0]),
            bounds=[(None, None)] * len(rhs), method="highs")
        if not separator.success:
            return {"index": index, "family": family,
                    "four_edges": four_edges, "status": "NUMERICAL_ONLY",
                    "seconds": round(time.time() - start, 3)}
        y = [F(float(z)).limit_denominator(10**9) for z in separator.x]
        exact = (sum(t * c for t, c in zip(rhs, y)) == -1
                 and all(y[0] + sum(y[i] for i, cols in
                                    enumerate(equations[1:], 1)
                                    if j in cols) >= 0
                         for j in range(len(COLUMNS))))
        if not exact:
            return {"index": index, "family": family,
                    "four_edges": four_edges,
                    "status": "FARKAS_RATIONALIZATION_FAILED",
                    "seconds": round(time.time() - start, 3)}
        return {"index": index, "family": family, "four_edges": four_edges,
                "status": "INFEASIBLE_EXACT",
                "support": sum(z != 0 for z in y),
                "max_denominator": max(z.denominator for z in y),
                "certificate": [[i, str(z)] for i, z in enumerate(y) if z],
                "seconds": round(time.time() - start, 3)}
    candidate = [F(float(x)).limit_denominator(10**9) for x in result.x]
    exact = (all(x >= 0 for x in candidate)
             and sum(candidate) == rhs[0]
             and all(sum(candidate[j] for j in cols) == target
                     for cols, target in zip(equations[1:], rhs[1:])))
    if not exact:
        return {"index": index, "family": family, "four_edges": four_edges,
                "status": "RATIONALIZATION_FAILED",
                "seconds": round(time.time() - start, 3)}
    return {"index": index, "family": family, "four_edges": four_edges,
            "status": "FEASIBLE_EXACT",
            "support": sum(x > 0 for x in candidate),
            "max_denominator": max(x.denominator for x in candidate),
            "certificate": [[j, str(x)] for j, x in enumerate(candidate) if x],
            "seconds": round(time.time() - start, 3)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--end", type=int, default=16)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--checkpoint",
                        default=os.path.join(
                            HERE, "audit_20261222_1517_seven.jsonl"))
    args = parser.parse_args()
    t0 = time.time()

    base = sum(1 << point for point in range(16))
    possible_centres = [base] + [
        base ^ (1 << a) ^ (1 << b)
        for a in range(16) for b in range(16, 32)]
    assert len(possible_centres) == 257
    cases = []
    orbit_count = star_count = 0
    for family, four_edges, blocks in M.seven_block_configurations(base):
        orbit_count += 1
        contained = any(
            all(sum((centre >> point & 1) != (block >> point & 1)
                    for point in range(32)) // 2 <= 1 for block in blocks)
            for centre in possible_centres)
        if contained:
            star_count += 1
            continue
        cases.append((len(cases), family,
                      [list(e) for e in four_edges], blocks))
    assert orbit_count == 1094 and star_count == 432 and len(cases) == 662
    print(f"orbits={orbit_count} contained_in_17_star={star_count} "
          f"outside_star={len(cases)} enumeration_seconds="
          f"{time.time() - t0:.1f}", flush=True)

    done = set()
    if os.path.exists(args.checkpoint):
        with open(args.checkpoint) as fh:
            for line in fh:
                if line.strip():
                    done.add(json.loads(line)["index"])
    chunk = [c for c in cases[args.start:args.end] if c[0] not in done]
    print(f"chunk=[{args.start},{args.end}) pending={len(chunk)} "
          f"already_done={len(done)}", flush=True)
    if chunk:
        equations, _ = build_equations(chunk[0][3])
        check_naive_equivalence(chunk[0][3], equations)
        print("naive_equivalence=ok", flush=True)

    results = []
    with open(args.checkpoint, "a") as fh:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            futures = {pool.submit(solve_case, c): c[0] for c in chunk}
            for future in as_completed(futures):
                record = future.result()
                fh.write(json.dumps(record) + "\n")
                fh.flush()
                results.append(record)
                print(f"case {record['index']} family={record['family']} "
                      f"{record['status']} support={record.get('support')} "
                      f"max_denominator={record.get('max_denominator')} "
                      f"seconds={record['seconds']}", flush=True)
    statuses = {}
    for r in results:
        statuses[r["status"]] = statuses.get(r["status"], 0) + 1
    print(f"chunk_done={len(results)} statuses={statuses} "
          f"total_seconds={time.time() - t0:.1f}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
