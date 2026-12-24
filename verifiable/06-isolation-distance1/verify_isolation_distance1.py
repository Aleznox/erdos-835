#!/usr/bin/env python3
"""Erdos #835, verifiable package 06: distance-1 isolation of the four
original central+6 configurations.

Claim: replacing one neighbour of any of the four configurations below,
keeping the other five neighbours and their tables fixed, never produces a
new central+6 configuration. Over all 2269 replacement tasks (every starter
disjoint from the central and the five kept neighbours), the only tables
found are the 24 controls (the omitted neighbour itself, 6 per
configuration).

Definitions (cyclic k=16 model, p=17): vertices Z/17. A starter is a perfect
matching of the nonzero residues using each circular distance 1..8 once;
starters are indexed by generation order (smallest free vertex, partner
increasing), 3857 in total. Triples are lexicographic combinations of 3
vertices from 0..16 (680). A table for (central, neighbour) is 40 triples,
one per translation orbit, covering each edge outside both matchings exactly
once, and pairwise triple-disjoint from the other five tables.

Method: this script re-derives the starters, verifies the four
configurations from the definitions, then compiles the embedded exact-cover
(DLX) C solver and runs all 2269 tasks in parallel worker processes, with no
node caps or timeouts. Every table returned is re-verified in Python from the
definitions. The 24 control tasks are the positive control: the same solver
must find a table for each omitted neighbour.
Requires: Python 3 standard library and a C compiler (cc/gcc/clang).
"""
import itertools, json, os, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor

CONFIGS = [{'source_tuple': 'greedy0', 'omit': 0, 'choice_no': 2, 'central': 0, 'neighbours': [472, 773, 1082, 1332, 1624, 2991], 'tables': [[13, 23, 35, 53, 60, 71, 75, 96, 143, 160, 173, 194, 203, 210, 241, 257, 263, 279, 298, 308, 318, 340, 371, 381, 387, 398, 409, 451, 455, 469, 481, 512, 522, 570, 575, 596, 614, 631, 659, 677], [8, 21, 32, 50, 59, 72, 87, 119, 146, 148, 183, 195, 201, 215, 235, 260, 262, 275, 295, 311, 322, 347, 359, 368, 403, 415, 440, 458, 462, 472, 483, 506, 520, 544, 573, 597, 641, 657, 663, 664], [1, 27, 42, 74, 79, 86, 95, 102, 149, 166, 192, 202, 209, 212, 237, 247, 256, 267, 273, 289, 319, 343, 366, 385, 389, 408, 445, 459, 460, 480, 491, 504, 524, 557, 566, 574, 582, 618, 652, 672], [4, 25, 33, 49, 63, 76, 104, 107, 142, 158, 163, 193, 198, 222, 236, 243, 251, 285, 290, 305, 342, 352, 369, 392, 399, 406, 422, 454, 467, 479, 508, 523, 537, 546, 561, 586, 616, 627, 645, 678], [7, 18, 40, 47, 62, 83, 88, 105, 141, 156, 168, 176, 182, 218, 234, 244, 252, 288, 307, 315, 317, 349, 370, 378, 404, 420, 427, 471, 495, 501, 518, 529, 538, 543, 588, 601, 603, 635, 668, 676], [10, 15, 43, 64, 80, 89, 97, 99, 139, 147, 174, 187, 190, 223, 240, 259, 268, 280, 296, 312, 324, 357, 360, 376, 386, 443, 447, 453, 461, 473, 487, 509, 517, 535, 559, 563, 619, 634, 636, 660]], 'verified': True, 'seventh_alternatives': 37, 'seventh_found': [], 'seventh_max_nodes': 24091, 'seventh_seconds': 0.19}, {'source_tuple': 'greedy0', 'omit': 2, 'choice_no': 16, 'central': 0, 'neighbours': [218, 472, 1082, 1332, 1624, 2239], 'tables': [[12, 23, 38, 43, 56, 79, 98, 103, 154, 169, 178, 185, 190, 198, 231, 240, 270, 283, 291, 313, 326, 341, 349, 381, 387, 401, 439, 458, 464, 471, 497, 507, 517, 529, 585, 601, 610, 625, 670, 678], [8, 21, 40, 48, 64, 65, 87, 114, 138, 166, 172, 187, 210, 223, 247, 259, 262, 275, 300, 302, 323, 345, 357, 367, 376, 394, 415, 443, 456, 473, 480, 506, 539, 559, 568, 599, 611, 638, 642, 671], [9, 15, 45, 58, 74, 80, 96, 112, 140, 157, 161, 184, 203, 219, 239, 257, 274, 288, 307, 315, 327, 343, 358, 384, 391, 395, 440, 447, 467, 488, 508, 515, 535, 543, 573, 580, 606, 609, 619, 666], [3, 25, 41, 51, 67, 78, 90, 100, 142, 155, 174, 194, 197, 224, 235, 249, 254, 278, 280, 301, 339, 359, 371, 380, 399, 406, 417, 452, 468, 470, 489, 513, 542, 556, 571, 589, 614, 632, 649, 676], [10, 17, 32, 53, 69, 89, 92, 115, 143, 153, 162, 173, 188, 222, 236, 245, 267, 281, 292, 305, 325, 340, 372, 373, 398, 405, 428, 474, 481, 509, 514, 537, 558, 560, 579, 582, 616, 635, 653, 661], [4, 20, 34, 52, 55, 99, 110, 118, 141, 149, 167, 195, 200, 218, 237, 246, 253, 261, 296, 303, 317, 351, 361, 389, 396, 442, 445, 466, 498, 504, 526, 544, 557, 569, 588, 592, 596, 618, 636, 644]], 'verified': True, 'seventh_alternatives': 40, 'seventh_found': [], 'seventh_max_nodes': 21862, 'seventh_seconds': 0.2}, {'source_tuple': 'seed835', 'omit': 1, 'choice_no': 2, 'central': 1121, 'neighbours': [2283, 3592, 2877, 1341, 3176, 2152], 'tables': [[12, 27, 35, 46, 64, 70, 80, 86, 120, 158, 166, 181, 192, 208, 253, 262, 277, 302, 309, 319, 328, 379, 389, 392, 411, 419, 439, 457, 477, 495, 502, 523, 533, 542, 561, 602, 618, 626, 637, 669], [6, 28, 38, 51, 55, 67, 100, 108, 122, 140, 153, 185, 199, 223, 225, 261, 283, 289, 311, 333, 340, 357, 391, 413, 417, 435, 453, 467, 479, 498, 505, 544, 545, 565, 588, 605, 613, 627, 644, 664], [2, 20, 30, 69, 82, 96, 101, 113, 128, 138, 167, 182, 203, 217, 234, 248, 266, 272, 314, 317, 353, 377, 381, 421, 431, 432, 450, 463, 478, 483, 489, 503, 520, 524, 559, 606, 609, 631, 649, 676], [10, 16, 36, 57, 73, 77, 91, 114, 126, 144, 157, 164, 193, 209, 226, 278, 285, 305, 306, 324, 344, 349, 393, 405, 427, 433, 442, 469, 474, 480, 510, 526, 536, 541, 571, 594, 628, 638, 645, 667], [8, 24, 40, 48, 56, 71, 76, 118, 130, 137, 150, 162, 213, 218, 232, 242, 250, 279, 313, 325, 334, 365, 375, 410, 422, 444, 497, 501, 514, 521, 525, 537, 549, 564, 576, 598, 611, 624, 639, 671], [0, 31, 45, 63, 81, 92, 109, 110, 141, 156, 165, 180, 200, 224, 237, 239, 251, 284, 303, 308, 321, 336, 354, 361, 438, 445, 455, 462, 486, 496, 522, 540, 546, 558, 570, 580, 600, 603, 633, 657]], 'verified': True, 'seventh_alternatives': 42, 'seventh_found': [], 'seventh_max_nodes': 23876, 'seventh_seconds': 0.23}, {'source_tuple': 'seed835', 'omit': 4, 'choice_no': 2, 'central': 1121, 'neighbours': [2283, 926, 3592, 2877, 3176, 678], 'tables': [[7, 26, 40, 53, 54, 79, 88, 99, 124, 135, 156, 192, 206, 224, 234, 256, 265, 287, 293, 322, 346, 359, 387, 411, 415, 434, 443, 477, 487, 501, 513, 523, 524, 540, 571, 578, 611, 634, 662, 676], [12, 19, 41, 47, 59, 73, 87, 95, 126, 142, 155, 187, 190, 214, 232, 241, 257, 270, 313, 325, 330, 345, 351, 416, 445, 459, 465, 476, 493, 498, 515, 536, 539, 589, 597, 618, 637, 650, 658, 665], [3, 27, 35, 44, 69, 84, 113, 114, 128, 137, 154, 196, 200, 207, 225, 253, 262, 279, 306, 328, 362, 383, 391, 413, 432, 446, 458, 475, 484, 495, 503, 521, 534, 544, 561, 588, 609, 632, 644, 655], [5, 28, 29, 56, 70, 92, 107, 115, 129, 145, 151, 167, 191, 209, 229, 247, 263, 278, 302, 335, 342, 355, 379, 405, 431, 441, 452, 468, 472, 488, 508, 528, 549, 574, 586, 598, 606, 639, 648, 679], [9, 16, 32, 64, 71, 89, 97, 100, 120, 158, 163, 185, 189, 217, 255, 261, 292, 309, 311, 326, 334, 360, 378, 388, 410, 421, 425, 433, 462, 483, 512, 531, 542, 548, 563, 568, 595, 635, 646, 668], [6, 23, 37, 43, 61, 76, 103, 118, 131, 140, 169, 184, 202, 211, 227, 249, 259, 271, 290, 324, 329, 381, 393, 417, 427, 436, 448, 464, 479, 497, 522, 529, 535, 553, 590, 605, 613, 629, 645, 671]], 'verified': True, 'seventh_alternatives': 43, 'seventh_found': [], 'seventh_max_nodes': 25989, 'seventh_seconds': 0.22}]
C_SOURCE = '/* Own DLX exact-cover solver for central+neighbour tables (21:37 run).\n   Input file: first line T; per task: central alt nforbidden f1..fn\n   Output per task: alt found(0/1) nodes [40 triple indices if found]\n   Definitions: starters = matchings of {1..16} with distances 1..8 once,\n   generated smallest-free-vertex, partner increasing (same order as the\n   Python driver, which reverifies every returned table). Triples are\n   lexicographic combinations of 0..16. Columns: 120 edges outside both\n   matchings + 40 translation orbits. Rows: candidate triples avoiding\n   forbidden triples and both matchings. Cap 1 solution. */\n#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n\nstatic int starters[3857][8][2], nstart;\nstatic int cur_edges[8][2];\nstatic void gen(int *freev, int nfree, int used_dist, int depth) {\n    if (nfree == 0) { memcpy(starters[nstart++], cur_edges, sizeof cur_edges); return; }\n    int v = freev[0];\n    for (int i = 1; i < nfree; i++) {\n        int u = freev[i];\n        int d = (u - v) % 17; if (d < 0) d += 17; if (d > 8) d = 17 - d;\n        if (used_dist & (1 << d)) continue;\n        int rest[16], rn = 0;\n        for (int j = 1; j < nfree; j++) if (j != i) rest[rn++] = freev[j];\n        cur_edges[depth][0] = v; cur_edges[depth][1] = u;\n        gen(rest, rn, used_dist | (1 << d), depth + 1);\n    }\n}\nstatic int edge_id[17][17];\nstatic int triples[680][3], triple_orbit[680];\nstatic int cmp3(const void *a, const void *b) {\n    const int *x = a, *y = b;\n    for (int i = 0; i < 3; i++) if (x[i] != y[i]) return x[i] - y[i];\n    return 0;\n}\nstatic void build_defs(void) {\n    int freev[16]; for (int i = 0; i < 16; i++) freev[i] = i + 1;\n    gen(freev, 16, 0, 0);\n    int id = 0;\n    for (int i = 0; i < 17; i++) for (int j = i + 1; j < 17; j++) edge_id[i][j] = edge_id[j][i] = id++;\n    int t = 0;\n    for (int i = 0; i < 17; i++) for (int j = i + 1; j < 17; j++) for (int k = j + 1; k < 17; k++) {\n        triples[t][0] = i; triples[t][1] = j; triples[t][2] = k; t++;\n    }\n    /* orbit id by canonical rotation, ids in sorted canonical order */\n    static int canon[680][3];\n    for (int i = 0; i < 680; i++) {\n        int best[3] = {99, 99, 99};\n        for (int s = 0; s < 17; s++) {\n            int r[3] = {(triples[i][0]+s)%17, (triples[i][1]+s)%17, (triples[i][2]+s)%17};\n            qsort(r, 3, sizeof(int), cmp3);\n            if (cmp3(r, best) < 0) memcpy(best, r, sizeof best);\n        }\n        memcpy(canon[i], best, sizeof best);\n    }\n    static int uniq[680][3]; int nu = 0;\n    for (int i = 0; i < 680; i++) {\n        int found = -1;\n        for (int j = 0; j < nu; j++) if (!cmp3(canon[i], uniq[j])) { found = j; break; }\n        if (found < 0) { memcpy(uniq[nu], canon[i], sizeof uniq[0]); found = nu++; }\n        triple_orbit[i] = found; /* temporary, remapped below */\n    }\n    /* sort uniq and remap so ids match Python sorted-orbit order (not\n       required for correctness, only for comparability) */\n    static int order[40];\n    for (int i = 0; i < nu; i++) order[i] = i;\n    for (int i = 0; i < nu; i++) for (int j = i + 1; j < nu; j++)\n        if (cmp3(uniq[order[j]], uniq[order[i]]) < 0) { int tmp = order[i]; order[i] = order[j]; order[j] = tmp; }\n    static int remap[40];\n    for (int i = 0; i < nu; i++) remap[order[i]] = i;\n    for (int i = 0; i < 680; i++) triple_orbit[i] = remap[triple_orbit[i]];\n    fprintf(stderr, "starters=%d orbits=%d\\n", nstart, nu);\n}\n\n/* DLX */\n#define MAXN (161 + 680 * 4)\nstatic int L[MAXN], R[MAXN], U[MAXN], D[MAXN], C[MAXN], S[161], ROW[MAXN];\nstatic int solution[40], nsol;\nstatic long nodes;\nstatic void cover(int c) {\n    L[R[c]] = L[c]; R[L[c]] = R[c];\n    for (int i = D[c]; i != c; i = D[i])\n        for (int j = R[i]; j != i; j = R[j]) { U[D[j]] = U[j]; D[U[j]] = D[j]; S[C[j]]--; }\n}\nstatic void uncover(int c) {\n    for (int i = U[c]; i != c; i = U[i])\n        for (int j = L[i]; j != i; j = L[j]) { S[C[j]]++; U[D[j]] = j; D[U[j]] = j; }\n    L[R[c]] = c; R[L[c]] = c;\n}\nstatic int search(int k) {\n    nodes++;\n    if (R[0] == 0) { nsol = k; return 1; }\n    int c = R[0];\n    for (int j = R[c]; j != 0; j = R[j]) if (S[j] < S[c]) c = j;\n    if (S[c] == 0) return 0;\n    cover(c);\n    for (int r = D[c]; r != c; r = D[r]) {\n        solution[k] = ROW[r];\n        for (int j = R[r]; j != r; j = R[j]) cover(C[j]);\n        if (search(k + 1)) return 1;\n        for (int j = L[r]; j != r; j = L[j]) uncover(C[j]);\n    }\n    uncover(c);\n    return 0;\n}\nstatic int solve(int central, int alt, char *forbidden) {\n    char banned[136] = {0};\n    for (int i = 0; i < 8; i++) {\n        banned[edge_id[starters[central][i][0]][starters[central][i][1]]] = 1;\n        banned[edge_id[starters[alt][i][0]][starters[alt][i][1]]] = 1;\n    }\n    int col_of_edge[136], ncol = 0;\n    for (int e = 0; e < 136; e++) col_of_edge[e] = banned[e] ? -1 : ncol++;\n    /* headers 0=root, 1..160 columns */\n    for (int i = 0; i <= 160; i++) {\n        L[i] = i - 1; R[i] = i + 1; U[i] = D[i] = i; C[i] = i; S[i] = 0;\n    }\n    L[0] = 160; R[160] = 0;\n    int n = 161;\n    for (int t = 0; t < 680; t++) {\n        if (forbidden[t]) continue;\n        int cols[4], ok = 1;\n        for (int i = 0; i < 3; i++) {\n            int e = edge_id[triples[t][i]][triples[t][(i + 1) % 3]];\n            if (banned[e]) { ok = 0; break; }\n            cols[i] = col_of_edge[e] + 1;\n        }\n        if (!ok) continue;\n        cols[3] = 120 + triple_orbit[t] + 1;\n        int first = n;\n        for (int i = 0; i < 4; i++) {\n            int c = cols[i];\n            C[n] = c; ROW[n] = t;\n            U[n] = U[c]; D[n] = c; D[U[c]] = n; U[c] = n; S[c]++;\n            L[n] = n - 1; R[n] = n + 1;\n            n++;\n        }\n        L[first] = n - 1; R[n - 1] = first;\n    }\n    nodes = 0; nsol = 0;\n    return search(0);\n}\nint main(int argc, char **argv) {\n    build_defs();\n    FILE *in = fopen(argv[1], "r"), *out = fopen(argv[2], "w");\n    int T; if (fscanf(in, "%d", &T) != 1) return 1;\n    for (int i = 0; i < T; i++) {\n        int central, alt, nf;\n        if (fscanf(in, "%d %d %d", &central, &alt, &nf) != 3) return 1;\n        char forbidden[680] = {0};\n        for (int j = 0; j < nf; j++) { int f; if (fscanf(in, "%d", &f) != 1) return 1; forbidden[f] = 1; }\n        int found = solve(central, alt, forbidden);\n        fprintf(out, "%d %d %ld", alt, found, nodes);\n        if (found) {\n            /* sort solution */\n            for (int a = 0; a < nsol; a++) for (int b = a + 1; b < nsol; b++)\n                if (solution[b] < solution[a]) { int tmp = solution[a]; solution[a] = solution[b]; solution[b] = tmp; }\n            for (int a = 0; a < nsol; a++) fprintf(out, " %d", solution[a]);\n        }\n        fprintf(out, "\\n");\n    }\n    fclose(in); fclose(out);\n    return 0;\n}\n'

STARTERS = []
def _gen(free, used, edges):
    if not free:
        STARTERS.append(tuple(edges)); return
    v = min(free)
    for u in sorted(free):
        if u == v: continue
        d = min((u - v) % 17, (v - u) % 17)
        if d in used: continue
        _gen(free - {v, u}, used | {d}, edges + [(v, u)])
_gen(set(range(1, 17)), set(), [])
EDGE_ID = {e: i for i, e in enumerate(itertools.combinations(range(17), 2))}
TRIPLES = list(itertools.combinations(range(17), 3))
def _orbit(t):
    return min(tuple(sorted((x + s) % 17 for x in t)) for s in range(17))
ORBITS = sorted({_orbit(t) for t in TRIPLES})
TRIPLE_ORBIT = [ORBITS.index(_orbit(t)) for t in TRIPLES]
TRIPLE_EMASK = [sum(1 << EDGE_ID[e] for e in itertools.combinations(t, 2)) for t in TRIPLES]
STARTER_EMASK = [sum(1 << EDGE_ID[tuple(sorted(e))] for e in s) for s in STARTERS]
ALL_EDGES = (1 << 136) - 1

def verify_table(central, neighbour, table):
    assert len(table) == 40 and len(set(table)) == 40
    assert len({TRIPLE_ORBIT[t] for t in table}) == 40
    cov = 0
    for t in table:
        assert not (TRIPLE_EMASK[t] & cov)
        cov |= TRIPLE_EMASK[t]
    assert cov == ALL_EDGES & ~STARTER_EMASK[central] & ~STARTER_EMASK[neighbour]

def disjoint(a, b):
    return not (STARTER_EMASK[a] & STARTER_EMASK[b])

def run_chunk(args):
    exe, chunk, tmp = args
    inp = os.path.join(tmp, f"in_{chunk[0][0]}.txt")
    outp = inp + ".out"
    with open(inp, "w") as f:
        f.write(f"{len(chunk)}\n")
        for idx, central, alt, forbidden in chunk:
            f.write(f"{central} {alt} {len(forbidden)} " + " ".join(map(str, forbidden)) + "\n")
    subprocess.run([exe, inp, outp], check=True, capture_output=True)
    res = []
    for line in open(outp):
        p = list(map(int, line.split()))
        res.append((p[0], p[3:] if p[1] else None, p[2]))
    assert len(res) == len(chunk)
    return res

def main():
    t0 = time.time()
    assert len(STARTERS) == 3857 and len(ORBITS) == 40 and len(TRIPLES) == 680
    for cfg in CONFIGS:
        ms = [cfg["central"]] + cfg["neighbours"]
        for a, b in itertools.combinations(ms, 2):
            assert disjoint(a, b)
        seen = set()
        for nb, tab in zip(cfg["neighbours"], cfg["tables"]):
            verify_table(cfg["central"], nb, tab)
            assert not (seen & set(tab)); seen |= set(tab)
    print("4 configurations verified from definitions")
    tasks = []
    for ci, cfg in enumerate(CONFIGS):
        for omit in range(6):
            keep = [n for i, n in enumerate(cfg["neighbours"]) if i != omit]
            forbidden = sorted(set().union(*[set(t) for i, t in enumerate(cfg["tables"]) if i != omit]))
            for alt in range(len(STARTERS)):
                if alt in keep or alt == cfg["central"]: continue
                if disjoint(alt, cfg["central"]) and all(disjoint(alt, k) for k in keep):
                    tasks.append((len(tasks), ci, omit, alt, cfg["central"], forbidden))
    assert len(tasks) == 2269, len(tasks)
    print("replacement tasks:", len(tasks), "(including 24 controls)")
    cc = next((c for c in ("cc", "gcc", "clang") if shutil.which(c)), None)
    assert cc, "a C compiler (cc/gcc/clang) is required"
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "dlx.c"); exe = os.path.join(tmp, "dlx")
        open(src, "w").write(C_SOURCE)
        subprocess.run([cc, "-O2", "-o", exe, src], check=True)
        workers = min(8, os.cpu_count() or 1)
        chunks = [[] for _ in range(workers)]
        for t in tasks:
            chunks[t[0] % workers].append((t[0], t[4], t[3], t[5]))
        with ProcessPoolExecutor(max_workers=workers) as ex:
            results = list(ex.map(run_chunk, [(exe, c, tmp) for c in chunks if c]))
    flat = {}
    for chunk, res in zip([c for c in chunks if c], results):
        for (idx, central, alt, _f), (ralt, table, nodes) in zip(chunk, res):
            assert ralt == alt
            flat[idx] = (table, nodes)
    found, controls, total_nodes = [], 0, 0
    for idx, ci, omit, alt, central, forbidden in tasks:
        table, nodes = flat[idx]; total_nodes += nodes
        if table is None: continue
        verify_table(central, alt, table)
        assert not (set(table) & set(forbidden))
        if alt == CONFIGS[ci]["neighbours"][omit]:
            controls += 1
        else:
            found.append((ci, omit, alt))
    print(f"tasks {len(tasks)}  tables found {controls + len(found)}  "
          f"controls {controls}/24  new configurations {len(found)}  "
          f"search nodes {total_nodes}")
    assert controls == 24, "positive control failed"
    assert not found, f"new distance-1 configurations: {found}"
    print(f"PASS in {time.time() - t0:.1f}s: distance-1 isolation holds for the "
          "four configurations; only the 24 controls reappear")

if __name__ == "__main__":
    main()
