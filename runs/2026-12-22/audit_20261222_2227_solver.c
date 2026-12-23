// Fresh exact-cover solver (Algorithm X with dancing links), written for the
// 2026-12-22 22:27 loop run. Input (stdin):
//   ncols nrows maxsol nodecap
//   then nrows lines: id k c1 ... ck
// Output: "found nodes capped" then one line per solution (row ids).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXCOL 512
#define MAXNODE 200000

static int L[MAXNODE], R[MAXNODE], U[MAXNODE], D[MAXNODE], C[MAXNODE], ROWID[MAXNODE], SZ[MAXCOL + 1];
static int ncols, maxsol, found, capped;
static long long nodes, nodecap;
static int solstack[MAXCOL], sols[64][MAXCOL], sollens[64];

static void cover(int c) {
    L[R[c]] = L[c]; R[L[c]] = R[c];
    for (int i = D[c]; i != c; i = D[i])
        for (int j = R[i]; j != i; j = R[j]) {
            U[D[j]] = U[j]; D[U[j]] = D[j]; SZ[C[j]]--;
        }
}
static void uncover(int c) {
    for (int i = U[c]; i != c; i = U[i])
        for (int j = L[i]; j != i; j = L[j]) {
            SZ[C[j]]++; U[D[j]] = j; D[U[j]] = j;
        }
    L[R[c]] = c; R[L[c]] = c;
}
static void search(int depth) {
    if (found >= maxsol || capped) return;
    if (++nodes > nodecap) { capped = 1; return; }
    if (R[0] == 0) {
        if (found < 64) {
            sollens[found] = depth;
            memcpy(sols[found], solstack, depth * sizeof(int));
        }
        found++;
        return;
    }
    int c = R[0], best = SZ[c];
    for (int j = R[c]; j != 0; j = R[j])
        if (SZ[j] < best) { best = SZ[j]; c = j; if (best <= 1) break; }
    if (best == 0) return;
    cover(c);
    for (int r = D[c]; r != c; r = D[r]) {
        solstack[depth] = ROWID[r];
        for (int j = R[r]; j != r; j = R[j]) cover(C[j]);
        search(depth + 1);
        for (int j = L[r]; j != r; j = L[j]) uncover(C[j]);
        if (found >= maxsol || capped) break;
    }
    uncover(c);
}
int main(void) {
    int nrows;
    if (scanf("%d %d %d %lld", &ncols, &nrows, &maxsol, &nodecap) != 4) return 2;
    if (ncols > MAXCOL) return 2;
    for (int c = 0; c <= ncols; c++) {
        L[c] = c - 1; R[c] = c + 1; U[c] = D[c] = c; C[c] = c; SZ[c] = 0;
    }
    L[0] = ncols; R[ncols] = 0;
    int nn = ncols + 1;
    for (int i = 0; i < nrows; i++) {
        int id, k;
        if (scanf("%d %d", &id, &k) != 2) return 2;
        int first = -1, prev = -1;
        for (int t = 0; t < k; t++) {
            int col; if (scanf("%d", &col) != 1) return 2;
            col += 1;
            if (nn >= MAXNODE) return 2;
            int node = nn++;
            C[node] = col; ROWID[node] = id;
            U[node] = U[col]; D[node] = col;
            D[U[col]] = node; U[col] = node; SZ[col]++;
            if (first < 0) { first = prev = node; L[node] = R[node] = node; }
            else {
                L[node] = prev; R[node] = first;
                R[prev] = node; L[first] = node; prev = node;
            }
        }
    }
    found = 0; capped = 0; nodes = 0;
    search(0);
    printf("%d %lld %d\n", found, nodes, capped);
    int shown = found < 64 ? found : 64;
    for (int s = 0; s < shown; s++) {
        for (int t = 0; t < sollens[s]; t++) printf("%d%c", sols[s][t], t + 1 == sollens[s] ? '\n' : ' ');
    }
    return 0;
}
