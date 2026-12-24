#!/usr/bin/env python3
"""Erdos #835 (k=16): the eight known central+6 configurations admit no
direct seventh neighbour. Self-contained exact check, standard library only.

Claim checked (and nothing more): for each of the eight explicit
central+6 configurations embedded below, every starter disjoint from the
central starter and from all six neighbours (a candidate seventh neighbour)
admits NO compatible table. This does not prove central+7 impossible in
general and does not resolve Erdos #835.

Definitions (cyclic model, p=17): a starter is a perfect matching of the
nonzero residues mod 17 using each circular distance 1..8 exactly once;
starters are enumerated in the deterministic order generated below
(3857 of them) and referred to by index. A table for a pair
(central, neighbour) is a set of 40 triples on Z/17 whose 120 edges are
exactly the edges in neither starter, containing exactly one triple from
each of the 40 translation orbits of triples. A central+6 configuration is
a central starter, six pairwise edge-disjoint neighbour starters (also
disjoint from the central), and one table per neighbour, the six tables
pairwise triple-disjoint.

Method: configurations are verified from these definitions. For every
candidate seventh neighbour, table existence is an exact-cover problem
(120 edge columns + 40 orbit columns; one row per admissible triple),
solved exhaustively by Algorithm X (dancing links). No caps, no timeouts,
no heuristics that can skip cases: the search tree is explored in full
until a solution is found or the tree is exhausted. A positive control
(the same solver, asked for a table that is known to exist) is run first.
"""
import os, sys, time
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from itertools import combinations

P = 17

def starters():
    out = []
    def rec(free, used_d, chosen):
        if not free:
            out.append(frozenset(chosen)); return
        x = min(free)
        for y in sorted(free - {x}):
            d = min((y - x) % P, (x - y) % P)
            if d not in used_d:
                rec(free - {x, y}, used_d | {d}, chosen + [(x, y)])
    rec(set(range(1, P)), set(), [])
    return out

S = starters()
assert len(S) == 3857
TRIPLES = list(combinations(range(P), 3))          # 680 triples, indexed
EDGES = frozenset(combinations(range(P), 2))       # 136 edges
TRI_EDGES = [tuple(combinations(t, 2)) for t in TRIPLES]
def orbit_of(t):
    return min(tuple(sorted((x - a) % P for x in t)) for a in t)
ORBITS = sorted({orbit_of(t) for t in TRIPLES})
assert len(ORBITS) == 40
OIDX = {o: i for i, o in enumerate(ORBITS)}
TRI_ORBIT = [OIDX[orbit_of(t)] for t in TRIPLES]

# (central, neighbours, tables); tables are lists of triple indices.
CONFIGS = [
    (0,[472,773,1082,1332,1624,2991],[[13,23,35,53,60,71,75,96,143,160,173,194,203,210,241,257,263,279,298,308,318,340,371,381,387,398,409,451,455,469,481,512,522,570,575,596,614,631,659,677],[8,21,32,50,59,72,87,119,146,148,183,195,201,215,235,260,262,275,295,311,322,347,359,368,403,415,440,458,462,472,483,506,520,544,573,597,641,657,663,664],[1,27,42,74,79,86,95,102,149,166,192,202,209,212,237,247,256,267,273,289,319,343,366,385,389,408,445,459,460,480,491,504,524,557,566,574,582,618,652,672],[4,25,33,49,63,76,104,107,142,158,163,193,198,222,236,243,251,285,290,305,342,352,369,392,399,406,422,454,467,479,508,523,537,546,561,586,616,627,645,678],[7,18,40,47,62,83,88,105,141,156,168,176,182,218,234,244,252,288,307,315,317,349,370,378,404,420,427,471,495,501,518,529,538,543,588,601,603,635,668,676],[10,15,43,64,80,89,97,99,139,147,174,187,190,223,240,259,268,280,296,312,324,357,360,376,386,443,447,453,461,473,487,509,517,535,559,563,619,634,636,660]]),
    (0,[218,472,1082,1332,1624,2239],[[12,23,38,43,56,79,98,103,154,169,178,185,190,198,231,240,270,283,291,313,326,341,349,381,387,401,439,458,464,471,497,507,517,529,585,601,610,625,670,678],[8,21,40,48,64,65,87,114,138,166,172,187,210,223,247,259,262,275,300,302,323,345,357,367,376,394,415,443,456,473,480,506,539,559,568,599,611,638,642,671],[9,15,45,58,74,80,96,112,140,157,161,184,203,219,239,257,274,288,307,315,327,343,358,384,391,395,440,447,467,488,508,515,535,543,573,580,606,609,619,666],[3,25,41,51,67,78,90,100,142,155,174,194,197,224,235,249,254,278,280,301,339,359,371,380,399,406,417,452,468,470,489,513,542,556,571,589,614,632,649,676],[10,17,32,53,69,89,92,115,143,153,162,173,188,222,236,245,267,281,292,305,325,340,372,373,398,405,428,474,481,509,514,537,558,560,579,582,616,635,653,661],[4,20,34,52,55,99,110,118,141,149,167,195,200,218,237,246,253,261,296,303,317,351,361,389,396,442,445,466,498,504,526,544,557,569,588,592,596,618,636,644]]),
    (1121,[2283,3592,2877,1341,3176,2152],[[12,27,35,46,64,70,80,86,120,158,166,181,192,208,253,262,277,302,309,319,328,379,389,392,411,419,439,457,477,495,502,523,533,542,561,602,618,626,637,669],[6,28,38,51,55,67,100,108,122,140,153,185,199,223,225,261,283,289,311,333,340,357,391,413,417,435,453,467,479,498,505,544,545,565,588,605,613,627,644,664],[2,20,30,69,82,96,101,113,128,138,167,182,203,217,234,248,266,272,314,317,353,377,381,421,431,432,450,463,478,483,489,503,520,524,559,606,609,631,649,676],[10,16,36,57,73,77,91,114,126,144,157,164,193,209,226,278,285,305,306,324,344,349,393,405,427,433,442,469,474,480,510,526,536,541,571,594,628,638,645,667],[8,24,40,48,56,71,76,118,130,137,150,162,213,218,232,242,250,279,313,325,334,365,375,410,422,444,497,501,514,521,525,537,549,564,576,598,611,624,639,671],[0,31,45,63,81,92,109,110,141,156,165,180,200,224,237,239,251,284,303,308,321,336,354,361,438,445,455,462,486,496,522,540,546,558,570,580,600,603,633,657]]),
    (1121,[2283,926,3592,2877,3176,678],[[7,26,40,53,54,79,88,99,124,135,156,192,206,224,234,256,265,287,293,322,346,359,387,411,415,434,443,477,487,501,513,523,524,540,571,578,611,634,662,676],[12,19,41,47,59,73,87,95,126,142,155,187,190,214,232,241,257,270,313,325,330,345,351,416,445,459,465,476,493,498,515,536,539,589,597,618,637,650,658,665],[3,27,35,44,69,84,113,114,128,137,154,196,200,207,225,253,262,279,306,328,362,383,391,413,432,446,458,475,484,495,503,521,534,544,561,588,609,632,644,655],[5,28,29,56,70,92,107,115,129,145,151,167,191,209,229,247,263,278,302,335,342,355,379,405,431,441,452,468,472,488,508,528,549,574,586,598,606,639,648,679],[9,16,32,64,71,89,97,100,120,158,163,185,189,217,255,261,292,309,311,326,334,360,378,388,410,421,425,433,462,483,512,531,542,548,563,568,595,635,646,668],[6,23,37,43,61,76,103,118,131,140,169,184,202,211,227,249,259,271,290,324,329,381,393,417,427,436,448,464,479,497,522,529,535,553,590,605,613,629,645,671]]),
    (1121,[678,775,1498,2877,3176,3592],[[13,20,41,51,61,67,79,99,124,135,192,197,214,219,235,249,250,290,304,317,351,380,386,420,424,443,445,477,481,493,497,515,547,550,559,572,605,622,640,653],[11,26,40,53,60,65,85,93,133,138,149,199,204,222,233,259,267,272,282,321,329,343,392,412,427,435,448,461,491,496,504,538,540,567,578,591,618,628,660,675],[10,19,38,43,59,91,96,103,126,141,152,166,194,224,236,241,256,265,310,325,330,339,387,419,449,455,463,478,492,535,552,558,560,577,593,604,610,629,630,647],[5,28,29,56,70,92,107,115,129,145,151,167,191,209,229,247,263,278,302,335,342,355,379,405,431,441,452,468,472,488,508,528,549,574,586,598,606,639,648,679],[9,16,32,64,71,89,97,100,120,158,163,185,189,217,255,261,292,309,311,326,334,360,378,388,410,421,425,433,462,483,512,531,542,548,563,568,595,635,646,668],[3,27,35,44,69,84,113,114,128,137,154,196,200,207,225,253,262,279,306,328,362,383,391,413,432,446,458,475,484,495,503,521,534,544,561,588,609,632,644,655]]),
    (1121,[2877,3176,678,15,1831,2145],[[8,27,33,51,57,69,83,110,129,144,149,161,198,224,225,267,277,282,294,332,347,354,379,414,428,432,452,465,477,501,513,517,524,570,606,617,639,649,655,667],[9,16,32,64,71,89,97,100,120,158,163,185,189,217,255,261,292,309,311,326,334,360,378,388,410,421,425,433,462,483,512,531,542,548,563,568,595,635,646,668],[6,23,37,43,61,76,103,118,131,140,169,184,202,211,227,249,259,271,290,324,329,381,393,417,427,436,448,464,479,497,522,529,535,553,590,605,613,629,645,671],[5,15,49,63,72,85,98,106,146,153,167,192,197,220,248,252,270,272,301,310,317,355,362,374,382,423,424,441,463,475,489,504,515,533,550,579,622,642,647,675],[11,26,36,46,56,73,79,104,128,142,152,160,196,222,226,245,279,284,293,319,348,356,375,409,454,459,467,490,494,508,520,527,532,560,578,611,630,643,652,665],[3,19,41,52,70,88,92,107,133,145,155,181,194,210,229,247,256,269,302,323,335,343,376,407,415,439,460,486,491,498,541,558,580,586,593,597,604,638,640,669]]),
    (1121,[2877,3176,678,15,1831,2501],[[8,27,33,51,57,69,83,110,129,144,149,161,198,224,225,267,277,282,294,332,347,354,379,414,428,432,452,465,477,501,513,517,524,570,606,617,639,649,655,667],[9,16,32,64,71,89,97,100,120,158,163,185,189,217,255,261,292,309,311,326,334,360,378,388,410,421,425,433,462,483,512,531,542,548,563,568,595,635,646,668],[6,23,37,43,61,76,103,118,131,140,169,184,202,211,227,249,259,271,290,324,329,381,393,417,427,436,448,464,479,497,522,529,535,553,590,605,613,629,645,671],[5,15,49,63,72,85,98,106,146,153,167,192,197,220,248,252,270,272,301,310,317,355,362,374,382,423,424,441,463,475,489,504,515,533,550,579,622,642,647,675],[11,26,36,46,56,73,79,104,128,142,152,160,196,222,226,245,279,284,293,319,348,356,375,409,454,459,467,490,494,508,520,527,532,560,578,611,630,643,652,665],[3,18,41,44,87,95,99,117,133,143,157,180,201,205,229,242,256,276,303,322,336,339,377,406,442,450,472,486,488,510,537,544,545,554,588,594,596,610,638,669]]),
    (1121,[2877,926,3592,494,2385,2657],[[5,21,29,54,88,104,107,112,131,138,152,162,213,218,228,245,267,282,315,337,343,376,384,406,423,436,455,472,482,504,509,519,538,543,571,593,596,622,630,646],[12,19,41,47,59,73,87,95,126,142,155,187,190,214,232,241,257,270,313,325,330,345,351,416,445,459,465,476,493,498,515,536,539,589,597,618,637,650,658,665],[3,27,35,44,69,84,113,114,128,137,154,196,200,207,225,253,262,279,306,328,362,383,391,413,432,446,458,475,484,495,503,521,534,544,561,588,609,632,644,655],[1,26,52,60,66,80,92,109,132,161,184,198,206,223,233,240,260,280,302,321,335,346,349,393,414,428,434,447,464,492,497,522,535,540,572,580,603,617,662,676],[0,30,53,70,76,89,99,115,144,157,163,188,189,215,234,244,250,277,294,308,348,356,359,379,407,420,427,442,470,501,508,512,517,528,547,613,625,633,639,659],[11,17,31,49,75,93,102,119,124,146,151,168,194,204,235,248,266,284,305,319,353,377,380,409,421,441,467,478,480,490,500,520,531,537,568,598,643,653,667,671]]),
]

def check_table(tb, central, nb, forbidden):
    assert len(tb) == 40 and len(set(tb)) == 40
    assert not (set(tb) & set(forbidden))
    assert Counter(e for i in tb for e in TRI_EDGES[i]) == Counter(EDGES - S[central] - S[nb])
    assert Counter(TRI_ORBIT[i] for i in tb) == Counter(range(40))

def check_config(central, nbs, tbs):
    for a, b in combinations([S[central]] + [S[i] for i in nbs], 2):
        assert a.isdisjoint(b), "starters not pairwise edge-disjoint"
    used = set()
    for nb, tb in zip(nbs, tbs):
        check_table(tb, central, nb, used)
        used |= set(tb)
    assert len(used) == 40 * len(nbs)
    return used

def exact_cover_solutions(rows, ncols, limit=1):
    """Exact cover by Algorithm X on bitmasks. rows: list of (row_id, [cols]).
    Returns (solutions as lists of row_ids, search nodes). Exhaustive:
    explores the whole tree unless `limit` solutions have been found.
    Column choice (fewest compatible rows) is exact pruning only: every
    row covering the chosen column is tried, so no case can be skipped."""
    masks = []
    col_rows = [[] for _ in range(ncols)]
    for idx, (rid, cols) in enumerate(rows):
        m = 0
        for c in cols:
            m |= 1 << c
            col_rows[c].append(idx)
        masks.append(m)
    full = (1 << ncols) - 1
    solutions, chosen, nodes = [], [], [0]
    def search(covered):
        nodes[0] += 1
        if covered == full:
            solutions.append([rows[i][0] for i in chosen]); return
        # uncovered column with fewest compatible rows
        best_rows = None
        rest = full & ~covered
        while rest:
            lsb = rest & -rest
            c = lsb.bit_length() - 1
            rest ^= lsb
            compat = [i for i in col_rows[c] if not masks[i] & covered]
            if not compat:
                return
            if best_rows is None or len(compat) < len(best_rows):
                best_rows = compat
                if len(compat) == 1:
                    break
        for i in best_rows:
            chosen.append(i)
            search(covered | masks[i])
            chosen.pop()
            if len(solutions) >= limit:
                return
    search(0)
    return solutions, nodes[0]

def table_rows(central, nb, forbidden):
    """Exact-cover rows for a table of (central, nb) avoiding forbidden triples."""
    blocked = S[central] | S[nb]
    target = sorted(EDGES - blocked)
    assert len(target) == 120
    eidx = {e: i for i, e in enumerate(target)}
    rows = []
    for tid in range(680):
        if tid in forbidden: continue
        es = TRI_EDGES[tid]
        if any(e in blocked for e in es): continue
        rows.append((tid, [eidx[e] for e in es] + [120 + TRI_ORBIT[tid]]))
    return rows

def _test_candidate(task):
    central, nb, used = task
    sols, nodes = exact_cover_solutions(table_rows(central, nb, used), 160)
    for sol in sols:
        check_table(sol, central, nb, used)  # would raise if bogus
    return len(sols), nodes


def main():
    t0 = time.time()
    print("starters re-derived:", len(S))
    # Positive control: with only five of cfg0's tables forbidden, the sixth
    # neighbour's own table exists; the solver must find one and it must verify.
    central, nbs, tbs = CONFIGS[0]
    used5 = check_config(central, nbs[:5], tbs[:5])
    sols, nodes = exact_cover_solutions(table_rows(central, nbs[5], used5), 160)
    assert len(sols) == 1, "positive control failed: known table not found"
    check_table(sols[0], central, nbs[5], used5)
    print(f"positive control: known table found and verified ({nodes} nodes)")
    total_cands = total_sols = total_nodes = 0
    for ci, (central, nbs, tbs) in enumerate(CONFIGS):
        used = check_config(central, nbs, tbs)
        ms = [S[central]] + [S[i] for i in nbs]
        cands = [i for i, s in enumerate(S) if all(s.isdisjoint(m) for m in ms)]
        # Candidates are independent; test them in parallel when possible.
        # Results are collected in candidate order, so output is deterministic.
        tasks = [(central, nb, used) for nb in cands]
        try:
            with ProcessPoolExecutor(max_workers=min(os.cpu_count() or 1, 8)) as ex:
                results = list(ex.map(_test_candidate, tasks))
        except Exception:
            results = [_test_candidate(t) for t in tasks]
        sols_found = sum(r[0] for r in results)
        nodes_sum = sum(r[1] for r in results)
        total_cands += len(cands); total_sols += sols_found; total_nodes += nodes_sum
        print(f"config {ci}: central {central}, neighbours {sorted(nbs)}: "
              f"seventh-neighbour candidates tested {len(cands)}, "
              f"with a compatible table {sols_found} ({nodes_sum} search nodes)",
              flush=True)
    dt = time.time() - t0
    print(f"TOTAL: {len(CONFIGS)} configurations, {total_cands} candidates tested, "
          f"{total_sols} with a compatible table, {total_nodes} search nodes, "
          f"{dt:.1f} s")
    if total_sols == 0 and total_cands == 335:
        print("PASS: none of the eight known central+6 configurations admits "
              "a direct seventh neighbour.")
        return 0
    print("FAIL: unexpected result (see counts above).")
    return 1

if __name__ == "__main__":
    sys.exit(main())
