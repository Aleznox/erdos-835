/* Exact-cover enumerator written from scratch for the 2026-12-21 22:17 run.
   Input (stdin): ncols nrows cap, then per row: id k c1..ck
   Output: "nodes N solutions M" then one line per solution: row ids.
   Classic dancing-links Algorithm X with min-column heuristic. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXCOLS 512
#define MAXROWS 4096
#define MAXK 8
#define MAXNODES (MAXROWS * MAXK + MAXCOLS + 5)

static int L[MAXNODES], R[MAXNODES], U[MAXNODES], D[MAXNODES];
static int C[MAXNODES], ROWID[MAXNODES], S[MAXCOLS + 1];
static int nnodes, ncols, cap;
static long long nodes;
static int sol[MAXCOLS], nsol_found, stop;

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
static void search(int k) {
    if (stop) return;
    nodes++;
    if (R[0] == 0) {
        nsol_found++;
        for (int i = 0; i < k; i++) printf("%d%c", sol[i], i + 1 == k ? '\n' : ' ');
        fflush(stdout);
        if (nsol_found >= cap) stop = 1;
        return;
    }
    int c = R[0], best = S[c];
    for (int j = R[c]; j != 0; j = R[j])
        if (S[j] < best) { best = S[j]; c = j; if (best == 0) break; }
    if (best == 0) return;
    cover(c);
    for (int r = D[c]; r != c && !stop; r = D[r]) {
        sol[k] = ROWID[r];
        for (int j = R[r]; j != r; j = R[j]) cover(C[j]);
        search(k + 1);
        for (int j = L[r]; j != r; j = L[j]) uncover(C[j]);
    }
    uncover(c);
}
int main(void) {
    int nrows;
    if (scanf("%d %d %d", &ncols, &nrows, &cap) != 3) return 1;
    for (int c = 0; c <= ncols; c++) {
        L[c] = c - 1; R[c] = c + 1; U[c] = D[c] = c; C[c] = c; S[c] = 0;
    }
    L[0] = ncols; R[ncols] = 0;
    nnodes = ncols + 1;
    for (int i = 0; i < nrows; i++) {
        int id, k;
        if (scanf("%d %d", &id, &k) != 2) return 1;
        int first = -1, prev = -1;
        for (int t = 0; t < k; t++) {
            int col; if (scanf("%d", &col) != 1) return 1;
            col++; /* 1-based header */
            int nd = nnodes++;
            C[nd] = col; ROWID[nd] = id;
            U[nd] = U[col]; D[nd] = col; D[U[col]] = nd; U[col] = nd;
            S[col]++;
            if (first < 0) { first = nd; L[nd] = R[nd] = nd; }
            else { L[nd] = prev; R[nd] = first; R[prev] = nd; L[first] = nd; }
            prev = nd;
        }
    }
    search(0);
    fprintf(stderr, "nodes %lld solutions %d\n", nodes, nsol_found);
    return 0;
}
