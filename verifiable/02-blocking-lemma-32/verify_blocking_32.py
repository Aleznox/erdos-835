#!/usr/bin/env python3
"""Erdos #835 (k=16): exact blocking lemma -- every table blocks exactly
32 of the 456 candidate triples of any other family of the same central,
and k pairwise compatible tables block exactly 32k. Self-contained check,
standard library only.

Definitions (cyclic model, p=17):
  * A starter is a perfect matching of the nonzero residues mod 17 using
    each circular distance 1..8 exactly once. Starters are enumerated in
    the deterministic order generated below (3857 of them) and referred
    to by index.
  * Fix a central starter C. A neighbour is a starter edge-disjoint
    from C. The family (candidate set) of a neighbour N is
        F(C, N) = { triples on Z/17 with no edge in C or in N }.
  * A table for (C, N) is a set of 40 triples whose 120 edges are
    exactly the edges in neither C nor N, with exactly one triple from
    each of the 40 translation orbits of triples. In particular a table
    is a 40-subset of F(C, N) partitioning the 120 remaining edges.
  * Tables for distinct neighbours are compatible if they are pairwise
    triple-disjoint. A candidate triple of a further family is blocked
    by earlier tables if it already occurs in one of them (a compatible
    later table cannot reuse it).

Claim (this, and nothing more): if C, N, N' are pairwise edge-disjoint
starters and T is a table for (C, N), then |F(C, N')| = 456 and
|T intersect F(C, N')| = 32. More generally, if N_1..N_k, N' are
neighbours of C, pairwise edge-disjoint, with pairwise compatible tables
T_1..T_k, then |(T_1 union ... union T_k) intersect F(C, N')| = 32k,
leaving exactly 456 - 32k unblocked candidates in F(C, N').

Why this is true (short counting proof; the script verifies every finite
ingredient below exhaustively, and also checks the conclusion directly
on explicit tables):
  * |F(C, N)| = 456: of the 680 triples, those meeting one of the 16
    edges of C union N number 16*15 - 16 = 224 (each such edge lies in
    15 triples; the 16 triples containing two of these edges -- one at
    each nonzero vertex, where the C-edge and N-edge meet -- are counted
    twice; no triple contains three, since C union N is a union of even
    cycles). Hence 680 - 224 = 456.
  * Exactly 32: the 8 edges of N' lie outside C union N (pairwise
    disjointness), so each lies in exactly one triple of T (T partitions
    the 120 edges outside C union N). No triple contains two edges of
    N' (they are vertex-disjoint; a triple has only 3 vertices), so
    exactly 8 triples of T contain an N'-edge and are outside F(C, N').
    The other 40 - 8 = 32 triples of T avoid C and N', i.e. lie in
    F(C, N').
  * 32k: the k tables are triple-disjoint, so their 32 blocked
    candidates each are distinct.

What the script does:
  1. Re-derives the 3857 starters and checks the definitions.
  2. Checks that no triple contains two edges of any starter, and that
     |F(C, N)| = 456 for every one of the 4,457,408 unordered
     edge-disjoint starter pairs (C, N) -- every central, every family.
  3. For the fixed central 1121, checks the structural ingredients for
     ALL ordered pairs of distinct mutually disjoint neighbours
     (2,995,278 ordered pairs; checked as unordered pairs, the
     ingredients being symmetric): all 8 edges of each neighbour lie
     outside the central and the other neighbour.
  4. Direct check on explicit tables: one known central+6 configuration
     (embedded below, verified from the definitions). For every subset
     of its 6 tables (k = 1..6) and every eligible target neighbour N'
     (edge-disjoint from the central and from the subset's neighbours),
     the blocked count is computed directly and must equal 32k.
     A positive control (each table meets its own family in all 40
     triples; the six tables block 192 candidates of a seventh
     neighbour's family) and a sensitivity control (dropping the
     disjointness hypothesis, the count need not be 32) are included.

The script does not enumerate all tables of all families: the claim
quantifies over arbitrary tables, and step 2-3 verify exhaustively the
finite facts that the counting proof above uses for an arbitrary table,
while step 4 verifies the conclusion itself on explicit tables against
every eligible target family. This lemma does not resolve Erdos #835
and no claim of bibliographic novelty is made.
"""
import sys
import time
from collections import Counter
from itertools import combinations

P = 17
FAILURES = []


def check(cond, msg):
    if not cond:
        FAILURES.append(msg)
        print("FAIL:", msg)
    return cond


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


# One known central+6 configuration: (central, neighbours, tables), tables
# as lists of triple indices in the order generated below. Verified from
# the definitions in step 4; nothing about it is assumed.
CONFIG = (1121, [678, 775, 1498, 2877, 3176, 3592], [[13, 20, 41, 51, 61, 67, 79, 99, 124, 135, 192, 197, 214, 219, 235, 249, 250, 290, 304, 317, 351, 380, 386, 420, 424, 443, 445, 477, 481, 493, 497, 515, 547, 550, 559, 572, 605, 622, 640, 653], [11, 26, 40, 53, 60, 65, 85, 93, 133, 138, 149, 199, 204, 222, 233, 259, 267, 272, 282, 321, 329, 343, 392, 412, 427, 435, 448, 461, 491, 496, 504, 538, 540, 567, 578, 591, 618, 628, 660, 675], [10, 19, 38, 43, 59, 91, 96, 103, 126, 141, 152, 166, 194, 224, 236, 241, 256, 265, 310, 325, 330, 339, 387, 419, 449, 455, 463, 478, 492, 535, 552, 558, 560, 577, 593, 604, 610, 629, 630, 647], [5, 28, 29, 56, 70, 92, 107, 115, 129, 145, 151, 167, 191, 209, 229, 247, 263, 278, 302, 335, 342, 355, 379, 405, 431, 441, 452, 468, 472, 488, 508, 528, 549, 574, 586, 598, 606, 639, 648, 679], [9, 16, 32, 64, 71, 89, 97, 100, 120, 158, 163, 185, 189, 217, 255, 261, 292, 309, 311, 326, 334, 360, 378, 388, 410, 421, 425, 433, 462, 483, 512, 531, 542, 548, 563, 568, 595, 635, 646, 668], [3, 27, 35, 44, 69, 84, 113, 114, 128, 137, 154, 196, 200, 207, 225, 253, 262, 279, 306, 328, 362, 383, 391, 413, 432, 446, 458, 475, 484, 495, 503, 521, 534, 544, 561, 588, 609, 632, 644, 655]])


def main():
    t0 = time.time()

    # ---- 1. Definitions -------------------------------------------------
    S = starters()
    check(len(S) == 3857, f"expected 3857 starters, got {len(S)}")
    for s in S:
        verts = [v for e in s for v in e]
        dists = sorted(min((y - x) % P, (x - y) % P) for x, y in s)
        if not (len(s) == 8 and sorted(verts) == list(range(1, P))
                and dists == list(range(1, 9))):
            check(False, f"starter fails definition: {sorted(s)}")
            break
    EDGES = list(combinations(range(P), 2))            # 136 edges
    EIDX = {e: i for i, e in enumerate(EDGES)}
    TRIPLES = list(combinations(range(P), 3))          # 680 triples
    TRI_EDGES = [tuple(combinations(t, 2)) for t in TRIPLES]
    check(len(EDGES) == 136 and len(TRIPLES) == 680, "edge/triple counts")

    def orbit_of(t):
        return min(tuple(sorted((x - a) % P for x in t)) for a in t)

    ORBITS = sorted({orbit_of(t) for t in TRIPLES})
    check(len(ORBITS) == 40, f"expected 40 triple orbits, got {len(ORBITS)}")
    OID = {o: i for i, o in enumerate(ORBITS)}
    TRI_ORBIT = [OID[orbit_of(t)] for t in TRIPLES]

    # Bitmasks: starter -> its 8 edges; triple -> its 3 edges;
    # starter -> the triples containing at least one of its edges.
    SM = []
    for s in S:
        m = 0
        for e in s:
            m |= 1 << EIDX[e]
        SM.append(m)
    TEM = []
    for es in TRI_EDGES:
        m = 0
        for e in es:
            m |= 1 << EIDX[e]
        TEM.append(m)
    EDGE_TRIPLES = [0] * len(EDGES)   # edge -> mask of triples containing it
    for tid, es in enumerate(TRI_EDGES):
        for e in es:
            EDGE_TRIPLES[EIDX[e]] |= 1 << tid
    check(all(m.bit_count() == 15 for m in EDGE_TRIPLES),
          "every edge must lie in exactly 15 triples")
    A = []                            # starter -> triples meeting it
    for s in S:
        m = 0
        for e in s:
            m |= EDGE_TRIPLES[EIDX[e]]
        A.append(m)
    ALL_TRIPLES = (1 << len(TRIPLES)) - 1

    def family_mask(c, n):
        """F(C, N): triples with no edge in C or N, as a 680-bit mask."""
        return ALL_TRIPLES & ~(A[c] | A[n])

    print(f"starters re-derived: {len(S)}; triples {len(TRIPLES)}; "
          f"orbits {len(ORBITS)}")

    # ---- 2. Ingredients for every starter and every family --------------
    # No triple contains two edges of a starter (matching edges are
    # vertex-disjoint), and each starter meets exactly 8*15 = 120 triples.
    check(all(m.bit_count() == 120 for m in A),
          "every starter must meet exactly 120 triples")
    worst = 0
    for sm in SM:
        for tm in TEM:
            c = (tm & sm).bit_count()
            if c > worst:
                worst = c
    check(worst == 1,
          f"max starter edges in one triple must be 1, got {worst}")
    print("no triple contains 2 edges of any starter "
          f"({len(S)} starters x {len(TRIPLES)} triples checked)")

    # |F(C, N)| = 456 for every edge-disjoint pair (every central, every
    # family). Unordered pairs suffice: F(C, N) = F(N, C).
    pairs = bad = 0
    for i in range(len(S)):
        si, ai = SM[i], A[i]
        for j in range(i + 1, len(S)):
            if not si & SM[j]:
                pairs += 1
                if 680 - (ai | A[j]).bit_count() != 456:
                    bad += 1
    check(pairs == 4457408, f"expected 4457408 disjoint pairs, got {pairs}")
    check(bad == 0, f"{bad} families do not have exactly 456 candidates")
    print(f"family size: |F(C,N)| = 456 for all {pairs} unordered "
          "edge-disjoint starter pairs")

    # ---- 3. All family pairs of one fixed central ------------------------
    C = 1121
    neighbours = [i for i in range(len(S)) if not SM[i] & SM[C]]
    check(len(neighbours) == 2275,
          f"central {C}: expected 2275 neighbours, got {len(neighbours)}")
    unordered = bad = 0
    for a in range(len(neighbours)):
        i = neighbours[a]
        rest_i = SM[C] | SM[i]
        for b in range(a + 1, len(neighbours)):
            j = neighbours[b]
            if not SM[i] & SM[j]:
                unordered += 1
                # All 8 edges of each neighbour lie outside C and the
                # other neighbour: with step 2 (no triple holds two of
                # them) and the table definition (partition of the 120
                # remaining edges), any table of either family has
                # exactly 8 triples meeting the other neighbour and
                # 40 - 8 = 32 triples inside the other family.
                if ((SM[j] & ~rest_i).bit_count() != 8
                        or (SM[i] & ~(SM[C] | SM[j])).bit_count() != 8):
                    bad += 1
    check(unordered == 1497639,
          f"expected 1497639 unordered disjoint neighbour pairs, "
          f"got {unordered}")
    check(bad == 0, f"{bad} neighbour pairs fail the 8-outside-edges check")
    print(f"central {C}: {len(neighbours)} neighbours, "
          f"{2 * unordered} ordered pairs of mutually disjoint neighbours, "
          "8 outside edges each (hence 40 - 8 = 32 blocked, any table)")

    # ---- 4. Direct check on explicit compatible tables -------------------
    central, nbs, tables = CONFIG
    check(central == C, "embedded configuration must use central 1121")
    for x, y in combinations([central] + nbs, 2):
        check(not SM[x] & SM[y], f"starters {x},{y} not edge-disjoint")
    table_masks = []
    used = 0
    for nb, tb in zip(nbs, tables):
        check(len(tb) == 40 and len(set(tb)) == 40,
              f"table for neighbour {nb} is not 40 distinct triples")
        covered = Counter(e for tid in tb for e in TRI_EDGES[tid])
        check(covered == Counter(set(EDGES) - S[central] - S[nb]),
              f"table for neighbour {nb} does not partition the "
              "120 remaining edges")
        check(Counter(TRI_ORBIT[tid] for tid in tb) == Counter(range(40)),
              f"table for neighbour {nb} misses a translation orbit")
        mask = 0
        for tid in tb:
            mask |= 1 << tid
        check(not mask & used, "embedded tables are not triple-disjoint")
        check(mask & ~family_mask(central, nb) == 0,
              f"table for neighbour {nb} is not inside its own family")
        used |= mask
        table_masks.append(mask)
    print(f"embedded central+6 configuration verified from definitions "
          f"(central {central}, neighbours {nbs})")

    fam_cache = {}

    def fam(n):
        if n not in fam_cache:
            fam_cache[n] = family_mask(central, n)
        return fam_cache[n]

    # Positive control: each table meets its own family in all 40 triples,
    # and the six tables together block 32*6 = 192 of the 456 candidates
    # of a seventh neighbour's family (first such neighbour found).
    own = [(table_masks[i] & fam(nbs[i])).bit_count() for i in range(6)]
    check(own == [40] * 6, f"positive control (own family): {own}")
    seventh = next(i for i in range(len(S))
                   if all(not SM[i] & SM[x] for x in [central] + nbs))
    blocked6 = (used & fam(seventh)).bit_count()
    check(blocked6 == 192, f"positive control (k=6): blocked {blocked6}")
    print(f"positive control: own-family intersections {own}; six tables "
          f"block {blocked6} of 456 candidates of seventh neighbour "
          f"{seventh} (leaving {456 - blocked6})")

    # Sensitivity control: without disjointness the count need not be 32.
    sens = None
    for i in neighbours:
        if SM[i] & SM[nbs[0]]:
            c = (table_masks[0] & fam(i)).bit_count()
            if c != 32:
                sens = (i, c)
                break
    check(sens is not None, "sensitivity control not found")
    if sens:
        print(f"sensitivity control: neighbour {sens[0]} shares an edge "
              f"with neighbour {nbs[0]} and the same table meets its "
              f"family in {sens[1]} triples, not 32 (disjointness matters)")

    # Every subset of the six tables, every eligible target family.
    total_checks = 0
    for k in range(1, 7):
        subsets = targets = 0
        lo = hi = None
        for subset in combinations(range(6), k):
            subsets += 1
            union = 0
            for i in subset:
                union |= table_masks[i]
            blockers = [central] + [nbs[i] for i in subset]
            for n in neighbours:
                if all(not SM[n] & SM[x] for x in blockers[1:]):
                    targets += 1
                    blocked = (union & fam(n)).bit_count()
                    lo = blocked if lo is None else min(lo, blocked)
                    hi = blocked if hi is None else max(hi, blocked)
                    if blocked != 32 * k:
                        check(False, f"k={k} subset {subset} target {n}: "
                                     f"blocked {blocked}, expected {32 * k}")
        total_checks += targets
        print(f"k={k}: {subsets} subsets x eligible target families = "
              f"{targets} direct checks, blocked min {lo} max {hi} "
              f"(expected {32 * k}, leaving {456 - 32 * k} of 456)")
    print(f"direct table checks total: {total_checks}")

    dt = time.time() - t0
    if FAILURES:
        print(f"FAIL: {len(FAILURES)} check(s) failed ({dt:.1f} s)")
        return 1
    print(f"PASS: every table blocks exactly 32 of the 456 candidates of "
          f"any other family of the same central; k compatible tables "
          f"block exactly 32k (k=1..6 checked directly). ({dt:.1f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
