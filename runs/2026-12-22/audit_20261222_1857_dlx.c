/* Fresh Algorithm X (dancing links) for exact cover, written 2026-12-22.
   Input: T tasks; per task: nprimary nsecondary nrows maxsol nodecap, then rows:
   columns 0..nprimary-1 must be covered exactly once; secondary columns
   (nprimary..) at most once (headers kept out of the root list).
   id k c1..ck. Output per task: RESULT found nodes capped, then one
   line per solution (row ids). Nodes = search calls. Capped = unknown. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXCOL 2048
#define MAXNODE 200000

static int L[MAXNODE], R[MAXNODE], U[MAXNODE], D[MAXNODE], C[MAXNODE];
static int S[MAXCOL + 1], ROWID[MAXNODE];
static int nn, ncols, maxsol;
static long long nodes, nodecap;
static int found, capped, sol[512], depth;
static int sols[64][512], sol_len[64];

static void cover(int c) {
    L[R[c]] = L[c]; R[L[c]] = R[c];
    for (int i = D[c]; i != c; i = D[i])
        for (int j = R[i]; j != i; j = R[j]) {
            U[D[j]] = U[j]; D[U[j]] = D[j]; S[C[j]]--;
        }
}
static void uncover(int c) {
    for (int i = U[c]; i != c; i = U[i])
        for (int j = L[i]; j != i; j = L[j]) {
            S[C[j]]++; U[D[j]] = j; D[U[j]] = j;
        }
    L[R[c]] = c; R[L[c]] = c;
}
static void search(void) {
    if (capped || found >= maxsol) return;
    if (++nodes > nodecap) { capped = 1; return; }
    if (R[0] == 0) {
        if (found < 64) {
            sol_len[found] = depth;
            memcpy(sols[found], sol, depth * sizeof(int));
        }
        found++;
        return;
    }
    int c = R[0], best = S[c];
    for (int j = R[c]; j != 0; j = R[j])
        if (S[j] < best) { best = S[j]; c = j; if (best == 0) break; }
    if (best == 0) return;
    cover(c);
    for (int r = D[c]; r != c; r = D[r]) {
        sol[depth++] = ROWID[r];
        for (int j = R[r]; j != r; j = R[j]) cover(C[j]);
        search();
        for (int j = L[r]; j != r; j = L[j]) uncover(C[j]);
        depth--;
        if (capped || found >= maxsol) break;
    }
    uncover(c);
}
int main(void) {
    int T;
    if (scanf("%d", &T) != 1) return 1;
    for (int t = 0; t < T; t++) {
        int nrows, nprimary, nsecondary;
        if (scanf("%d %d %d %d %lld", &nprimary, &nsecondary, &nrows, &maxsol, &nodecap) != 5)
            return 1;
        ncols = nprimary + nsecondary;
        nn = ncols + 1;
        for (int c = 0; c <= ncols; c++) {
            L[c] = c - 1; R[c] = c + 1; U[c] = D[c] = c; S[c] = 0;
        }
        L[0] = nprimary; R[nprimary] = 0;
        for (int c = nprimary + 1; c <= ncols; c++) L[c] = R[c] = c;
        for (int i = 0; i < nrows; i++) {
            int id, k;
            if (scanf("%d %d", &id, &k) != 2) return 1;
            int first = -1, prev = -1;
            for (int q = 0; q < k; q++) {
                int col; if (scanf("%d", &col) != 1) return 1;
                col++; /* 0-based input to 1-based header */
                int nd = nn++;
                if (nd >= MAXNODE) return 2;
                C[nd] = col; ROWID[nd] = id;
                U[nd] = U[col]; D[nd] = col;
                D[U[col]] = nd; U[col] = nd; S[col]++;
                if (first < 0) { first = nd; L[nd] = R[nd] = nd; }
                else {
                    L[nd] = prev; R[nd] = first;
                    R[prev] = nd; L[first] = nd;
                }
                prev = nd;
            }
        }
        nodes = 0; found = 0; capped = 0; depth = 0;
        search();
        printf("RESULT %d %lld %d\n", found, nodes, capped);
        int shown = found < 64 ? found : 64;
        for (int s = 0; s < shown; s++) {
            for (int q = 0; q < sol_len[s]; q++)
                printf("%d%c", sols[s][q], q + 1 == sol_len[s] ? '\n' : ' ');
        }
        fflush(stdout);
    }
    return 0;
}
