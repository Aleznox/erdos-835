#!/usr/bin/env python3
"""Counting-heuristic analysis of central+6 table families (own code, 2026-12-21).

Reads the already-enumerated table families (greedy0, seed835) and compares
exact compatible-choice counts against independence heuristics, to judge
whether the observed 5->6 blocking is structural or expected by counting.
Tables are 40 triple-indices from the 680 triples of a 17-set.

Method: tables as 680-bit masks; disjointness adjacency between families as
bitsets over table indices; compatible-choice counts by intersecting
adjacency bitsets (popcount at the last level).
"""
import itertools
import json
import math
from collections import Counter
from pathlib import Path

BASE = str(Path(__file__).resolve().parent) + "/"


def load(name):
    fams = []
    for i in range(6):
        tables = json.load(open(f"{BASE}{name}_tables{i}.json"))
        assert all(len(t) == 40 and len(set(t)) == 40 for t in tables)
        fams.append(tables)
    return fams


def analyse(name):
    fams = load(name)
    sizes = [len(f) for f in fams]
    masks = [[sum(1 << t for t in table) for table in f] for f in fams]
    cand = []
    freq = []
    for f in fams:
        c = Counter()
        for table in f:
            c.update(table)
        freq.append(c)
        cand.append(set(c))

    # Adjacency: adj[i][a] = dict j -> bitmask of tables in family j
    # disjoint from table a of family i. Also exact pair statistics.
    adj = [[dict() for _ in range(sizes[i])] for i in range(6)]
    pair_stats = []
    for i, j in itertools.combinations(range(6), 2):
        disjoint = 0
        for a, ma in enumerate(masks[i]):
            bits = 0
            for b, mb in enumerate(masks[j]):
                if not ma & mb:
                    bits |= 1 << b
            adj[i][a][j] = bits
            disjoint += bits.bit_count()
        for b, mb in enumerate(masks[j]):
            bits = 0
            for a, ma in enumerate(masks[i]):
                if not ma & mb:
                    bits |= 1 << a
            adj[j][b][i] = bits
        n = sizes[i] * sizes[j]
        mean_inter = sum(freq[i][t] * freq[j][t] for t in range(680)) / n
        pair_stats.append({
            "pair": [i, j], "disjoint": disjoint, "total": n,
            "rate": disjoint / n, "mean_intersection": mean_inter,
            "candidate_intersection": len(cand[i] & cand[j]),
        })

    def count_subset(subset):
        if len(subset) == 1:
            return sizes[subset[0]]
        order = sorted(subset, key=lambda i: sizes[i])
        first, rest = order[0], order[1:]
        total = 0
        # stack entries: (level into rest, allowed bitmask per remaining family)
        for a in range(sizes[first]):
            allowed = tuple(adj[first][a][j] for j in rest)
            stack = [(0, allowed)]
            while stack:
                k, allowed = stack.pop()
                if k == len(rest) - 1:
                    total += allowed[k].bit_count()
                    continue
                fam = rest[k]
                bits = allowed[k]
                while bits:
                    lsb = bits & -bits
                    b = lsb.bit_length() - 1
                    bits ^= lsb
                    new = tuple(
                        allowed[m] & adj[fam][b][rest[m]]
                        for m in range(k + 1, len(rest)))
                    if all(new):
                        stack.append((k + 1, allowed[:k + 1] + new))
        return total

    counts = {}
    for r in range(1, 7):
        for subset in itertools.combinations(range(6), r):
            counts[subset] = count_subset(subset)

    by_size = {}
    for r in range(1, 7):
        vals = sorted(v for s, v in counts.items() if len(s) == r)
        by_size[r] = {"min": vals[0], "max": vals[-1],
                      "mean": sum(vals) / len(vals), "values": vals}

    total_choices = math.prod(sizes)
    p_rand = math.comb(640, 40) / math.comb(680, 40)
    h1 = total_choices * p_rand ** 15
    h2 = total_choices * math.prod(p["rate"] for p in pair_stats)
    h3 = total_choices * math.prod(
        math.exp(-p["mean_intersection"]) for p in pair_stats)

    survival = []
    for r in range(1, 6):
        ratios = []
        for subset in itertools.combinations(range(6), r):
            base = counts[subset]
            if base == 0:
                continue
            for j in range(6):
                if j not in subset:
                    ratios.append(counts[tuple(sorted(subset + (j,)))] / base)
        survival.append({
            "from_size": r,
            "mean_extensions_per_choice": sum(ratios) / len(ratios),
            "min_extensions": min(ratios), "max_extensions": max(ratios),
        })

    return {
        "tuple": name, "family_sizes": sizes,
        "candidate_sizes": [len(c) for c in cand],
        "candidate_union": len(set().union(*cand)),
        "pair_stats": pair_stats, "compatible_by_size": by_size,
        "total_choices": total_choices,
        "heuristic_H1_random40of680": h1,
        "heuristic_H2_exact_pair_rates": h2,
        "heuristic_H3_poisson_exact_means": h3,
        "random40_disjoint_rate": p_rand, "survival": survival,
    }


def main():
    out = [analyse("central_greedy0"), analyse("central_seed835")]
    with open(BASE + "central_counting_heuristic.json", "w") as fh:
        json.dump(out, fh, indent=1)
    for r in out:
        print("==", r["tuple"], "sizes", r["family_sizes"],
              "cand", r["candidate_sizes"], "union", r["candidate_union"])
        rates = [p["rate"] for p in r["pair_stats"]]
        means = [p["mean_intersection"] for p in r["pair_stats"]]
        print(f"pair disjoint rate: min {min(rates):.4f} mean {sum(rates)/15:.4f} "
              f"max {max(rates):.4f}  (random 40/680: {r['random40_disjoint_rate']:.4f})")
        print(f"mean intersection:  min {min(means):.3f} mean {sum(means)/15:.3f} "
              f"max {max(means):.3f}  (random: {40*40/680:.3f})")
        for k in range(1, 7):
            b = r["compatible_by_size"][k]
            print(f" compatible size {k}: min {b['min']} mean {b['mean']:.1f} max {b['max']}")
        print(f"total choices {r['total_choices']:.3e}")
        print(f"H1 random-subset heuristic expected 6-choices: {r['heuristic_H1_random40of680']:.3f}")
        print(f"H2 exact pair-rate heuristic:                  {r['heuristic_H2_exact_pair_rates']:.4f}")
        print(f"H3 Poisson exact-mean heuristic:               {r['heuristic_H3_poisson_exact_means']:.4f}")
        for s in r["survival"]:
            print(f" extensions {s['from_size']}->{s['from_size']+1}: "
                  f"mean {s['mean_extensions_per_choice']:.3f} "
                  f"range [{s['min_extensions']:.3f}, {s['max_extensions']:.3f}]")


if __name__ == "__main__":
    main()
