"""Verify pair-class representatives and sample exact-cover pair tables.

The representatives file has one ``i j size`` line per multiplier class of
edge-disjoint order-17 starters, as written by ``starter_pair_orbits.py``.
This script first checks independently that the multiplier orbits of the
representatives partition all edge-disjoint starter pairs.  It then takes a
deterministic systematic sample from each class-size stratum and, for every
sampled pair, counts triple tables (exact covers) up to an explicit cap.
A capped count is a lower bound on the number of tables, never an exact
total unless the search finishes below the cap.
"""

import argparse
import json
import statistics
import subprocess
import time
from collections import Counter
from itertools import combinations

import numpy as np

from starters import starters

P = 17
S = starters(P)
N = len(S)
EDGES17 = list(combinations(range(P), 2))
EDGE_ID = {edge: q for q, edge in enumerate(EDGES17)}
TRIPLES = list(combinations(range(P), 3))


def orbit_key(triple):
    return min(tuple(sorted((x - a) % P for x in triple)) for a in triple)


ORBIT_KEYS = sorted({orbit_key(t) for t in TRIPLES})
ORBIT_ID = {key: q for q, key in enumerate(ORBIT_KEYS)}
assert N == 3857
assert len(ORBIT_KEYS) == 40


def scaled_index():
    """scaled[i][h-1] = index of starter i multiplied by h (mod 17)."""
    index = {matching: i for i, matching in enumerate(S)}
    scaled = []
    for matching in S:
        row = []
        for h in range(1, P):
            image = tuple(
                sorted(
                    tuple(sorted((h * a % P, h * b % P))) for a, b in matching
                )
            )
            row.append(index[image])
        scaled.append(row)
    return scaled


def load_representatives(path):
    representatives = []
    with open(path, encoding="ascii") as handle:
        for line in handle:
            i, j, size = (int(field) for field in line.split())
            assert 0 <= i < j < N
            assert size in (8, 16)
            representatives.append((i, j, size))
    assert representatives == sorted(
        representatives, key=lambda record: (record[2], record[0], record[1])
    )
    assert len({(i, j) for i, j, _ in representatives}) == len(representatives)
    return representatives


def verify_partition(representatives):
    """Expand every orbit and compare with all disjoint pairs, from scratch."""
    masks = []
    for matching in S:
        mask = 0
        for edge in matching:
            mask |= 1 << EDGE_ID[edge]
        masks.append(mask)

    scaled = scaled_index()
    total = sum(size for _, _, size in representatives)
    orbit_codes = np.empty(total, dtype=np.uint32)
    pos = 0
    for i, j, size in representatives:
        orbit = set()
        for h in range(P - 1):
            a, b = scaled[i][h], scaled[j][h]
            if a > b:
                a, b = b, a
            assert not masks[a] & masks[b]
            orbit.add(a * N + b)
        assert len(orbit) == size
        orbit_codes[pos : pos + size] = sorted(orbit)
        pos += size
    assert pos == total
    orbit_codes.sort()
    assert np.all(orbit_codes[1:] != orbit_codes[:-1]), "orbits overlap"

    disjoint_codes = np.empty(total, dtype=np.uint32)
    pos = 0
    for i in range(N):
        left = masks[i]
        base = i * N
        for j in range(i + 1, N):
            if not left & masks[j]:
                disjoint_codes[pos] = base + j
                pos += 1
    assert pos == total, (pos, total)
    disjoint_codes.sort()
    assert np.array_equal(orbit_codes, disjoint_codes)
    return total


def systematic_sample(stratum, count):
    """Deterministic evenly spaced sample; no randomness or seed."""
    assert 0 < count <= len(stratum)
    return [stratum[(2 * k + 1) * len(stratum) // (2 * count)] for k in range(count)]


def count_tables(i, j, cap, counter, timeout):
    """Count exact-cover triple tables for starters i, j, stopping at cap.

    Columns are the 120 edges of K17 outside the two matchings plus the 40
    translation orbits of triples.  Counting is delegated to the compiled
    ``enumerate.c`` exact-cover counter (``counter`` path), which branches
    on the uncovered column with the fewest available rows.  A timeout is
    reported as unresolved (``count_capped=None``), never as zero.
    """
    started = time.perf_counter()
    forbidden = set(S[i]) | set(S[j])
    assert len(forbidden) == 16
    # Orbit columns come first: the counter breaks minimum-degree ties by
    # column index, and this ordering was consistently faster on hard
    # pilot instances than edges-first.
    edge_column = {
        edge: 40 + q
        for q, edge in enumerate(e for e in EDGES17 if e not in forbidden)
    }
    assert len(edge_column) == 120
    row_triples = []
    lines = []
    for triple in TRIPLES:
        edges = list(combinations(triple, 2))
        if any(edge in forbidden for edge in edges):
            continue
        row_triples.append(triple)
        columns = [ORBIT_ID[orbit_key(triple)]]
        columns.extend(edge_column[edge] for edge in edges)
        lines.append(" ".join(map(str, columns)))
    candidates = len(row_triples)
    assert candidates == 456
    payload = f"{candidates}\n" + "\n".join(lines) + "\n"
    build_seconds = time.perf_counter() - started
    try:
        run = subprocess.run(
            [counter, str(cap)],
            input=payload,
            text=True,
            capture_output=True,
            timeout=timeout,
            check=True,
        )
    except subprocess.TimeoutExpired:
        return {
            "i": i,
            "j": j,
            "candidates": candidates,
            "count_capped": None,
            "cap": cap,
            "cap_reached": False,
            "nodes": None,
            "seconds": time.perf_counter() - started,
            "build_seconds": build_seconds,
            "timeout": True,
            "first_table": None,
        }
    nodes, count = (int(field) for field in run.stderr.split())
    first = None
    if count:
        first = [row_triples[int(field)] for field in run.stdout.split()]
        assert len(first) == 40
    return {
        "i": i,
        "j": j,
        "candidates": candidates,
        "count_capped": count,
        "cap": cap,
        "cap_reached": count >= cap,
        "nodes": nodes,
        "seconds": time.perf_counter() - started,
        "build_seconds": build_seconds,
        "timeout": False,
        "first_table": first,
    }


def verify_table(i, j, table):
    """Independent check of one table, without the solver's masks."""
    assert table is not None and len(table) == 40
    forbidden = set(S[i]) | set(S[j])
    edge_counts = Counter()
    orbit_counts = Counter()
    for triple in table:
        assert len(set(triple)) == 3
        for edge in combinations(sorted(triple), 2):
            assert edge not in forbidden
            edge_counts[edge] += 1
        orbit_counts[orbit_key(tuple(sorted(triple)))] += 1
    assert edge_counts == Counter(set(EDGES17) - forbidden)
    assert orbit_counts == Counter(ORBIT_KEYS)


def summarise(results):
    seconds = [result["seconds"] for result in results]
    resolved = [r for r in results if r["count_capped"] is not None]
    return {
        "sampled": len(results),
        "resolved": len(resolved),
        "timeouts": len(results) - len(resolved),
        "with_table": sum(r["count_capped"] > 0 for r in resolved),
        "without_table": sum(r["count_capped"] == 0 for r in resolved),
        "cap_reached": sum(r["cap_reached"] for r in resolved),
        "count_capped_min": min((r["count_capped"] for r in resolved), default=None),
        "count_capped_median": (
            statistics.median(r["count_capped"] for r in resolved)
            if resolved
            else None
        ),
        "nodes_min": min((r["nodes"] for r in resolved), default=None),
        "nodes_median": (
            statistics.median(r["nodes"] for r in resolved) if resolved else None
        ),
        "nodes_max": max((r["nodes"] for r in resolved), default=None),
        "seconds_total": sum(seconds),
        "seconds_min": min(seconds),
        "seconds_median": statistics.median(seconds),
        "seconds_mean": statistics.mean(seconds),
        "seconds_max": max(seconds),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("representatives")
    parser.add_argument("--sample8", type=int, default=20)
    parser.add_argument("--sample16", type=int, default=180)
    parser.add_argument("--cap", type=int, default=256)
    parser.add_argument(
        "--counter",
        default="./pair_counter",
        help="compiled enumerate.c binary (cc -O3 enumerate.c -o pair_counter)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=60.0,
        help="per-class timeout in seconds; a timeout proves nothing",
    )
    parser.add_argument("--out", help="optional JSON file with per-class results")
    parser.add_argument(
        "--skip-partition-check",
        action="store_true",
        help="skip the independent partition verification (not recommended)",
    )
    args = parser.parse_args()
    assert args.cap > 0

    representatives = load_representatives(args.representatives)
    histogram = Counter(size for _, _, size in representatives)
    print(f"representatives={len(representatives)}")
    print(f"class_size_histogram={dict(sorted(histogram.items()))}")
    assert len(representatives) == 278_658
    assert histogram == Counter({16: 278_518, 8: 140})

    if not args.skip_partition_check:
        started = time.perf_counter()
        total = verify_partition(representatives)
        print(
            f"partition_verified_pairs={total} "
            f"partition_check_seconds={time.perf_counter() - started:.3f}"
        )

    strata = {
        size: [record for record in representatives if record[2] == size]
        for size in (8, 16)
    }
    sample = systematic_sample(strata[8], args.sample8) + systematic_sample(
        strata[16], args.sample16
    )
    print(
        "sample_rule=systematic within (size,i,j)-sorted strata, "
        f"indices floor((2k+1)*N/(2n)); sample8={args.sample8} "
        f"sample16={args.sample16} cap={args.cap}"
    )

    results = []
    for i, j, size in sample:
        result = count_tables(i, j, args.cap, args.counter, args.timeout)
        result["class_size"] = size
        if result["first_table"] is not None:
            verify_table(i, j, result["first_table"])
        results.append(result)

    summary = {
        "all": summarise(results),
        "size8": summarise([r for r in results if r["class_size"] == 8]),
        "size16": summarise([r for r in results if r["class_size"] == 16]),
    }
    for name, values in summary.items():
        print(name, json.dumps(values, sort_keys=True))

    if args.out:
        payload = {
            "sample_rule": (
                "systematic within (size,i,j)-sorted strata; "
                "indices floor((2k+1)*N/(2n))"
            ),
            "cap": args.cap,
            "summary": summary,
            "results": results,
        }
        with open(args.out, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=1, sort_keys=True)
            handle.write("\n")
        print(f"results_written={args.out}")


if __name__ == "__main__":
    main()
