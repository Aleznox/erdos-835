/* Exact-cover search (Algorithm X, dancing links), written for the
   2026-12-22 04:57 run. Input: T tasks; each task header
   "ncols nrows maxsol nodecap", then nrows lines "id k c1..ck".
   Output per task: "RESULT found nodes capped" then up to 64 solution
   lines of row ids. Node = one recursive search call. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXCOL 512
#define MAXNODE 200000

static int L[MAXNODE], R[MAXNODE], U[MAXNODE], D[MAXNODE], C[MAXNODE];
static int ROWID[MAXNODE], SZ[MAXCOL + 1];
static int sol[512], soln;
static long nodes, nodecap;
static int found, maxsol, capped;
static int sols[64][512], solsz[64];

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
static void search(void) {
    if (capped || found >= maxsol) return;
    if (++nodes > nodecap) { capped = 1; return; }
    if (R[0] == 0) {
        if (found < 64) {
            solsz[found] = soln;
            memcpy(sols[found], sol, sizeof(int) * soln);
        }
        found++;
        return;
    }
    int c = R[0];
    for (int j = R[c]; j != 0; j = R[j])
        if (SZ[j] < SZ[c]) c = j;
    if (SZ[c] == 0) return;
    cover(c);
    for (int r = D[c]; r != c; r = D[r]) {
        sol[soln++] = ROWID[r];
        for (int j = R[r]; j != r; j = R[j]) cover(C[j]);
        search();
        for (int j = L[r]; j != r; j = L[j]) uncover(C[j]);
        soln--;
        if (capped || found >= maxsol) break;
    }
    uncover(c);
}
int main(void) {
    int T;
    if (scanf("%d", &T) != 1) return 1;
    for (int t = 0; t < T; t++) {
        int ncols, nrows;
        if (scanf("%d %d %d %ld", &ncols, &nrows, &maxsol, &nodecap) != 4)
            return 1;
        for (int c = 0; c <= ncols; c++) {
            L[c] = c - 1; R[c] = c + 1; U[c] = D[c] = c; SZ[c] = 0; C[c] = c;
        }
        L[0] = ncols; R[ncols] = 0;
        int nn = ncols + 1;
        for (int i = 0; i < nrows; i++) {
            int id, k;
            if (scanf("%d %d", &id, &k) != 2) return 1;
            int first = -1, prev = -1;
            for (int j = 0; j < k; j++) {
                int col; if (scanf("%d", &col) != 1) return 1;
                int c = col + 1, x = nn++;
                C[x] = c; ROWID[x] = id; SZ[c]++;
                U[x] = U[c]; D[x] = c; D[U[c]] = x; U[c] = x;
                if (first < 0) { first = x; L[x] = R[x] = x; }
                else {
                    L[x] = prev; R[x] = first;
                    R[prev] = x; L[first] = x;
                }
                prev = x;
            }
        }
        nodes = 0; found = 0; capped = 0; soln = 0;
        search();
        printf("RESULT %d %ld %d\n", found, nodes, capped);
        int shown = found < 64 ? found : 64;
        for (int i = 0; i < shown; i++) {
            for (int j = 0; j < solsz[i]; j++)
                printf("%d%c", sols[i][j], j + 1 == solsz[i] ? '\n' : ' ');
        }
        fflush(stdout);
    }
    return 0;
}
