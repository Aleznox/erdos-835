/* Fresh exact-cover solver (Knuth Algorithm X, dancing links) written for
   the 2026-12-22 04:17 run. Protocol on stdin:
     T                      number of tasks
     per task: C R MAXSOL NODECAP
               then R lines: ROWID K c1 ... cK   (columns 0..C-1)
   Per task prints: RESULT found nodes capped
   followed by up to 64 solution lines (space-separated row ids). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXC 512
#define MAXN 200000

static int L[MAXN], Rr[MAXN], U[MAXN], D[MAXN], COL[MAXN], ROWID[MAXN], SZ[MAXC + 1];
static int nnodes, ncols;
static long long nodes, nodecap;
static int maxsol, found, capped, depth;
static int stack_row[512];
static int sols[64][512];
static int sol_len[64];

static void cover(int c) {
    L[Rr[c]] = L[c]; Rr[L[c]] = Rr[c];
    for (int i = D[c]; i != c; i = D[i])
        for (int j = Rr[i]; j != i; j = Rr[j]) {
            U[D[j]] = U[j]; D[U[j]] = D[j]; SZ[COL[j]]--;
        }
}
static void uncover(int c) {
    for (int i = U[c]; i != c; i = U[i])
        for (int j = L[i]; j != i; j = L[j]) {
            SZ[COL[j]]++; U[D[j]] = j; D[U[j]] = j;
        }
    L[Rr[c]] = c; Rr[L[c]] = c;
}
static void search(void) {
    if (capped || found >= maxsol) return;
    nodes++;
    if (nodes > nodecap) { capped = 1; return; }
    if (Rr[0] == 0) {
        if (found < 64) {
            sol_len[found] = depth;
            memcpy(sols[found], stack_row, depth * sizeof(int));
        }
        found++;
        return;
    }
    int c = Rr[0], best = SZ[c];
    for (int j = Rr[c]; j != 0; j = Rr[j])
        if (SZ[j] < best) { best = SZ[j]; c = j; if (best == 0) break; }
    if (best == 0) return;
    cover(c);
    for (int r = D[c]; r != c; r = D[r]) {
        stack_row[depth++] = ROWID[r];
        for (int j = Rr[r]; j != r; j = Rr[j]) cover(COL[j]);
        search();
        for (int j = L[r]; j != r; j = L[j]) uncover(COL[j]);
        depth--;
        if (capped || found >= maxsol) break;
    }
    uncover(c);
}
int main(void) {
    int T;
    if (scanf("%d", &T) != 1) return 1;
    for (int t = 0; t < T; t++) {
        int R;
        if (scanf("%d %d %d %lld", &ncols, &R, &maxsol, &nodecap) != 4) return 1;
        /* header node 0, column headers 1..ncols */
        for (int c = 0; c <= ncols; c++) {
            L[c] = c - 1; Rr[c] = c + 1; U[c] = D[c] = c; COL[c] = c; SZ[c] = 0;
        }
        L[0] = ncols; Rr[ncols] = 0;
        nnodes = ncols + 1;
        for (int i = 0; i < R; i++) {
            int rid, k;
            if (scanf("%d %d", &rid, &k) != 2) return 1;
            int first = -1, prev = -1;
            for (int j = 0; j < k; j++) {
                int col; if (scanf("%d", &col) != 1) return 1;
                int node = nnodes++, hdr = col + 1;
                COL[node] = hdr; ROWID[node] = rid;
                U[node] = U[hdr]; D[node] = hdr;
                D[U[hdr]] = node; U[hdr] = node;
                SZ[hdr]++;
                if (first < 0) first = node;
                if (prev >= 0) { Rr[prev] = node; L[node] = prev; }
                prev = node;
            }
            if (first >= 0) { Rr[prev] = first; L[first] = prev; }
        }
        nodes = 0; found = 0; capped = 0; depth = 0;
        search();
        printf("RESULT %d %lld %d\n", found, nodes, capped);
        int shown = found < 64 ? found : 64;
        for (int s = 0; s < shown; s++) {
            for (int i = 0; i < sol_len[s]; i++)
                printf("%d%c", sols[s][i], i + 1 == sol_len[s] ? '\n' : ' ');
        }
        fflush(stdout);
    }
    return 0;
}
