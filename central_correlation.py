#!/usr/bin/env python3
"""Why do compatible central+6 choices die faster than independence predicts?

Own code, 2026-12-21 (lane A). Reads already-enumerated families
(greedy0, seed835). Two diagnostics:

1. Depletion vs structure: for every compatible choice of k tables
   (k=1..5, all subsets of the 6 families) and every remaining family j,
   compare the ACTUAL number of tables of j disjoint from the choice
   against the prediction if tables of j were uniformly random
   40-subsets of its 456 candidate triples:
       |F_j| * C(456 - |U cap Cand_j|, 40) / C(456, 40)
   where U is the union of the k chosen tables (40k distinct triples).
   Ratio ~1  => depletion of candidates explains the die-off.
   Ratio <<1 => extra structure (tables cluster on shared triples).

2. Rarity: mean within-family frequency of the triples used by tables
   that participate in compatible 5-choices vs all tables. If surviving
   tables use rarer triples, conditioning selects atypical tables.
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
    cand_mask = []
    freq = []
    for f in fams:
        c = Counter()
        for table in f:
            c.update(table)
        freq.append(c)
        cand_mask.append(sum(1 << t for t in c))
        assert len(c) == 456

    # adj[i][a][j] = bitmask of tables in family j disjoint from table a of i
    adj = [[dict() for _ in range(sizes[i])] for i in range(6)]
    for i, j in itertools.combinations(range(6), 2):
        for a, ma in enumerate(masks[i]):
            bits = 0
            for b, mb in enumerate(masks[j]):
                if not ma & mb:
                    bits |= 1 << b
            adj[i][a][j] = bits
        for b, mb in enumerate(masks[j]):
            bits = 0
            for a, ma in enumerate(masks[i]):
                if not ma & mb:
                    bits |= 1 << a
            adj[j][b][i] = bits

    logC = lambda n, k: (math.lgamma(n + 1) - math.lgamma(k + 1)
                         - math.lgamma(n - k + 1)) if 0 <= k <= n else -1e18
    denom = logC(456, 40)

    # Enumerate compatible choices for every subset, tracking union mask
    # and allowed bitmasks for remaining families.
    # stats[k] = [sum_actual, sum_predicted, n_pairs, sum_used_in_cand]
    stats = {k: [0.0, 0.0, 0, 0.0] for k in range(1, 6)}
    participants5 = [set() for _ in range(6)]

    for subset in itertools.chain.from_iterable(
            itertools.combinations(range(6), r) for r in range(1, 6)):
        rest = [j for j in range(6) if j not in subset]
        order = list(subset)
        # stack: (pos, chosen list, union mask, allowed dict for rest+later)
        def rec(pos, chosen, union, allowed):
            if pos == len(order):
                k = len(order)
                for j in rest:
                    actual = allowed[j].bit_count()
                    used = (union & cand_mask[j]).bit_count()
                    pred = sizes[j] * math.exp(logC(456 - used, 40) - denom)
                    s = stats[k]
                    s[0] += actual
                    s[1] += pred
                    s[2] += 1
                    s[3] += used
                if k == 5:
                    for fam_i, a in zip(order, chosen):
                        participants5[fam_i].add(a)
                return
            fam = order[pos]
            bits = allowed[fam]
            while bits:
                lsb = bits & -bits
                a = lsb.bit_length() - 1
                bits ^= lsb
                new_allowed = dict(allowed)
                ok = True
                for j in range(6):
                    if j != fam and j not in order[:pos + 1]:
                        new_allowed[j] = allowed[j] & adj[fam][a][j]
                        if j in order[pos + 1:] and not new_allowed[j]:
                            ok = False
                            break
                if ok:
                    rec(pos + 1, chosen + [a], union | masks[fam][a],
                        new_allowed)
        full = {j: (1 << sizes[j]) - 1 for j in range(6)}
        rec(0, [], 0, full)

    depletion = {}
    for k in range(1, 6):
        actual, pred, n, used = stats[k]
        depletion[k] = {
            "choice_family_pairs": n,
            "mean_actual_extensions": actual / n,
            "mean_predicted_extensions_random40of456": pred / n,
            "ratio_actual_over_predicted": actual / pred if pred else None,
            "mean_used_triples_in_candidate_set": used / n,
        }

    # Exact overlap: every table of family i has exactly 32 of its 40
    # triples in the candidate set of any other family j. Proof: the 8
    # edges of neighbour j's matching lie outside central+i matchings,
    # so each is covered by exactly one table triple; a matching's edges
    # are disjoint, so no triple covers two of them; hence exactly 8
    # table triples contain a j-edge and the other 32 are j-candidates.
    overlap_dist = Counter()
    for i, j in itertools.permutations(range(6), 2):
        for table in fams[i]:
            overlap_dist[sum(1 for t in table if cand_mask[j] >> t & 1)] += 1

    rarity = []
    for i in range(6):
        all_mean = sum(freq[i][t] for table in fams[i] for t in table) \
            / (40 * sizes[i])
        part = sorted(participants5[i])
        part_mean = (sum(freq[i][t] for a in part for t in fams[i][a])
                     / (40 * len(part))) if part else None
        rarity.append({
            "family": i, "tables": sizes[i],
            "participants_in_5choices": len(part),
            "mean_triple_freq_all_tables": all_mean,
            "mean_triple_freq_participants": part_mean,
        })

    return {"tuple": name, "family_sizes": sizes,
            "depletion": depletion, "rarity": rarity,
            "table_candidate_overlap_distribution":
                {str(k): v for k, v in sorted(overlap_dist.items())}}


def main():
    out = [analyse("central_greedy0"), analyse("central_seed835")]
    with open(BASE + "central_correlation.json", "w") as fh:
        json.dump(out, fh, indent=1)
    for r in out:
        print("==", r["tuple"], "sizes", r["family_sizes"])
        for k in range(1, 6):
            d = r["depletion"][k]
            print(f" k={k}: actual ext {d['mean_actual_extensions']:.3f} "
                  f"predicted {d['mean_predicted_extensions_random40of456']:.3f} "
                  f"ratio {d['ratio_actual_over_predicted']:.3f} "
                  f"(used-in-cand {d['mean_used_triples_in_candidate_set']:.1f}, "
                  f"pairs {d['choice_family_pairs']})")
        for x in r["rarity"]:
            print(f" fam{x['family']}: participants {x['participants_in_5choices']}"
                  f"/{x['tables']} mean triple freq all "
                  f"{x['mean_triple_freq_all_tables']:.2f} participants "
                  f"{x['mean_triple_freq_participants']:.2f}")


if __name__ == "__main__":
    main()
