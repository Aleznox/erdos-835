/* Exact-cover solver (Algorithm X, MRV column choice), written for the
   03:27 run. Input: ntasks; per task "ncols nrows maxsol nodecap" then
   rows "id k c1..ck". Output per task: "task found nodes capped" then
   one line per solution with the chosen row ids. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXCOL 512
#define MAXNODE 400000

static int L[MAXNODE], R[MAXNODE], U[MAXNODE], D[MAXNODE];
static int C[MAXNODE], ROWID[MAXNODE], SZ[MAXCOL + 1];
static long long nodes, cap;
static int maxsol, found, capped, sol[512], depth;
static int sols[64][512], soll[64];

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
    if (found >= maxsol || capped) return;
    if (++nodes > cap) { capped = 1; return; }
    if (R[0] == 0) {
        if (found < 64) {
            memcpy(sols[found], sol, depth * sizeof(int));
            soll[found] = depth;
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
        sol[depth++] = ROWID[r];
        for (int j = R[r]; j != r; j = R[j]) cover(C[j]);
        search();
        for (int j = L[r]; j != r; j = L[j]) uncover(C[j]);
        depth--;
        if (found >= maxsol || capped) break;
    }
    uncover(c);
}

int main(void) {
    int ntasks;
    if (scanf("%d", &ntasks) != 1) return 1;
    for (int t = 0; t < ntasks; t++) {
        int ncols, nrows;
        long long cp;
        if (scanf("%d %d %d %lld", &ncols, &nrows, &maxsol, &cp) != 4)
            return 1;
        cap = cp;
        for (int c = 0; c <= ncols; c++) {
            L[c] = c - 1; R[c] = c + 1; U[c] = D[c] = c; SZ[c] = 0;
        }
        L[0] = ncols; R[ncols] = 0;
        int nn = ncols + 1;
        for (int i = 0; i < nrows; i++) {
            int id, k, first = -1, prev = -1;
            if (scanf("%d %d", &id, &k) != 2) return 1;
            for (int j = 0; j < k; j++) {
                int col;
                if (scanf("%d", &col) != 1) return 1;
                int c = col + 1, x = nn++;
                C[x] = c; ROWID[x] = id;
                U[x] = U[c]; D[x] = c; D[U[c]] = x; U[c] = x; SZ[c]++;
                if (first < 0) { first = x; L[x] = R[x] = x; }
                else {
                    L[x] = prev; R[x] = first;
                    R[prev] = x; L[first] = x;
                }
                prev = x;
            }
        }
        nodes = 0; found = 0; capped = 0; depth = 0;
        search();
        printf("task %d %lld %d\n", found, nodes, capped);
        int shown = found < 64 ? found : 64;
        for (int s = 0; s < shown; s++) {
            for (int j = 0; j < soll[s]; j++)
                printf("%d%c", sols[s][j], j + 1 == soll[s] ? '\n' : ' ');
        }
        fflush(stdout);
    }
    return 0;
}
