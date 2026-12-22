/* Fresh exact-cover search (Algorithm X, dancing links) for the
   2026-12-22 02:47 run. Input: number of tasks; per task a header
   "ncols nrows maxsol nodecap" then nrows lines "id k c1..ck".
   Output per task: "task found nodes capped" then one line per
   solution with its row ids. Node = one search call. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXCOL 512
#define MAXNODE 200000

static int L[MAXNODE], R[MAXNODE], U[MAXNODE], D[MAXNODE];
static int C[MAXNODE], S[MAXCOL + 1], ROWID[MAXNODE];
static int ncol, nnodes, sol[512], depth;
static long long nodes, nodecap;
static int found, maxsol, capped;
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
    int c = R[0];
    for (int j = R[c]; j != 0; j = R[j])
        if (S[j] < S[c]) c = j;
    if (S[c] == 0) return;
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
    int ntasks;
    if (scanf("%d", &ntasks) != 1) return 1;
    for (int t = 0; t < ntasks; t++) {
        int nrows;
        if (scanf("%d %d %d %lld", &ncol, &nrows, &maxsol, &nodecap) != 4)
            return 1;
        for (int i = 0; i <= ncol; i++) {
            L[i] = i - 1; R[i] = i + 1; U[i] = D[i] = i; S[i] = 0; C[i] = i;
        }
        L[0] = ncol; R[ncol] = 0;
        nnodes = ncol + 1;
        for (int r = 0; r < nrows; r++) {
            int id, k;
            if (scanf("%d %d", &id, &k) != 2) return 1;
            int first = -1, prev = -1;
            for (int i = 0; i < k; i++) {
                int col; if (scanf("%d", &col) != 1) return 1;
                int h = col + 1, x = nnodes++;
                C[x] = h; ROWID[x] = id; S[h]++;
                U[x] = U[h]; D[x] = h; D[U[h]] = x; U[h] = x;
                if (first < 0) { first = x; L[x] = R[x] = x; }
                else { L[x] = prev; R[x] = first; R[prev] = x; L[first] = x; }
                prev = x;
            }
        }
        nodes = 0; found = 0; capped = 0; depth = 0;
        search();
        printf("task %d %lld %d\n", found, nodes, capped);
        int shown = found < 64 ? found : 64;
        for (int i = 0; i < shown; i++) {
            for (int j = 0; j < sol_len[i]; j++)
                printf("%d%c", sols[i][j], j + 1 == sol_len[i] ? '\n' : ' ');
        }
        fflush(stdout);
    }
    return 0;
}
