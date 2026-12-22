/* Dancing-links exact cover written fresh for the 2026-12-22 02:17 CET
   run. Protocol: T tasks; per task "ncols nrows cap nodecap" then nrows
   lines "id k c1..ck" (0-based columns). Output per task:
   "task found nodes capped" followed by `found` lines, one solution
   (row ids) per line. Column choice: first column with <=1 rows in
   index order, else smallest column (first on ties). Node = search()
   call. Capped means nodecap exceeded: result unknown, not empty. */
#include <stdio.h>
#include <stdlib.h>

#define MAXCOLS 512
#define MAXROWS 8192
#define MAXK 16
#define MAXNODES (MAXCOLS + 1 + MAXROWS * MAXK)
#define MAXSOL 32

static int L[MAXNODES], R[MAXNODES], U[MAXNODES], D[MAXNODES];
static int COL[MAXNODES], ROWID[MAXNODES], SZ[MAXCOLS + 1];
static long long nodes, nodecap;
static int cap, found, capped;
static int chosen[MAXCOLS];
static int sols[MAXSOL][MAXCOLS], sol_len[MAXSOL];

static void cover(int c) {
    L[R[c]] = L[c]; R[L[c]] = R[c];
    for (int i = D[c]; i != c; i = D[i])
        for (int j = R[i]; j != i; j = R[j]) {
            U[D[j]] = U[j]; D[U[j]] = D[j]; SZ[COL[j]]--;
        }
}
static void uncover(int c) {
    for (int i = U[c]; i != c; i = U[i])
        for (int j = L[i]; j != i; j = L[j]) {
            SZ[COL[j]]++; U[D[j]] = j; D[U[j]] = j;
        }
    L[R[c]] = c; R[L[c]] = c;
}

static void search(int depth) {
    if (found >= cap || capped) return;
    if (++nodes > nodecap) { capped = 1; return; }
    if (R[0] == 0) {
        if (found < MAXSOL) {
            sol_len[found] = depth;
            for (int i = 0; i < depth; i++) sols[found][i] = chosen[i];
        }
        found++;
        return;
    }
    int best = -1, bestn = 1 << 30;
    for (int c = R[0]; c != 0; c = R[c]) {
        if (SZ[c] < bestn) { bestn = SZ[c]; best = c; }
        if (SZ[c] <= 1) { best = c; bestn = SZ[c]; break; }
    }
    if (bestn == 0) return;
    cover(best);
    for (int r = D[best]; r != best; r = D[r]) {
        chosen[depth] = ROWID[r];
        for (int j = R[r]; j != r; j = R[j]) cover(COL[j]);
        search(depth + 1);
        for (int j = L[r]; j != r; j = L[j]) uncover(COL[j]);
        if (found >= cap || capped) break;
    }
    uncover(best);
}

int main(void) {
    int T;
    if (scanf("%d", &T) != 1) return 1;
    for (int t = 0; t < T; t++) {
        int ncols, nrows; long long nc;
        if (scanf("%d %d %d %lld", &ncols, &nrows, &cap, &nc) != 4) return 1;
        nodecap = nc;
        if (ncols > MAXCOLS || nrows > MAXROWS || cap > MAXSOL) return 2;
        for (int c = 0; c <= ncols; c++) {
            L[c] = c - 1; R[c] = c + 1; U[c] = D[c] = c; COL[c] = c; SZ[c] = 0;
        }
        L[0] = ncols; R[ncols] = 0;
        int nn = ncols + 1;
        for (int r = 0; r < nrows; r++) {
            int id, k;
            if (scanf("%d %d", &id, &k) != 2) return 1;
            if (k > MAXK || nn + k > MAXNODES) return 2;
            int first = nn;
            for (int j = 0; j < k; j++) {
                int c0; if (scanf("%d", &c0) != 1) return 1;
                int c = c0 + 1, node = nn++;
                COL[node] = c; ROWID[node] = id;
                U[node] = U[c]; D[node] = c; D[U[c]] = node; U[c] = node;
                SZ[c]++;
                L[node] = node - 1; R[node] = node + 1;
            }
            L[first] = nn - 1; R[nn - 1] = first;
        }
        nodes = 0; found = 0; capped = 0;
        search(0);
        printf("task %d %lld %d\n", found, nodes, capped);
        for (int s = 0; s < found && s < MAXSOL; s++) {
            for (int i = 0; i < sol_len[s]; i++)
                printf("%d%c", sols[s][i], i + 1 == sol_len[s] ? '\n' : ' ');
        }
        fflush(stdout);
    }
    return 0;
}
