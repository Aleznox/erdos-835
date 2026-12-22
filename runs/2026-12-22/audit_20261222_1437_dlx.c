/* Algorithm X variant DLX, 2026-12-22 14:37 run.
   Same I/O as audit_20261222_1407_dlx.c. argv[1] = branching mode:
     0 = MRV over all columns, ties by column order (baseline)
     1 = MRV over orbit columns only (input cols 120..159)
     2 = MRV over edge columns only (input cols 0..119)
     3 = MRV over all, ties prefer orbit columns
   Modes 1/2 are complete: selecting a row covers all 4 of its columns
   (removing rows sharing any), so 40 pairwise column-disjoint rows cover
   all 120 edge and all 40 orbit columns; branching on one column type
   only still reaches every exact cover, depth exactly 40. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXCOL 512
#define MAXNODE 200000

static int L[MAXNODE], R[MAXNODE], U[MAXNODE], D[MAXNODE], C[MAXNODE];
static int S[MAXCOL + 1], ROWID[MAXNODE];
static int nn, ncols, maxsol, mode;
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
static int allowed(int c) { /* c is 1-based header; input col = c-1 */
    if (mode == 1) return c - 1 >= 120;
    if (mode == 2) return c - 1 < 120;
    return 1;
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
    int c = -1, best = 1 << 30;
    for (int j = R[0]; j != 0; j = R[j]) {
        if (!allowed(j)) continue;
        if (S[j] < best ||
            (mode == 3 && S[j] == best && c > 0 && c - 1 < 120 && j - 1 >= 120)) {
            best = S[j]; c = j;
            if (best == 0 && mode != 3) break;
        }
    }
    if (c < 0 || best == 0) return;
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
int main(int argc, char **argv) {
    mode = argc > 1 ? atoi(argv[1]) : 0;
    int T;
    if (scanf("%d", &T) != 1) return 1;
    for (int t = 0; t < T; t++) {
        int nrows;
        if (scanf("%d %d %d %lld", &ncols, &nrows, &maxsol, &nodecap) != 4)
            return 1;
        nn = ncols + 1;
        for (int c = 0; c <= ncols; c++) {
            L[c] = c - 1; R[c] = c + 1; U[c] = D[c] = c; S[c] = 0;
        }
        L[0] = ncols; R[ncols] = 0;
        for (int i = 0; i < nrows; i++) {
            int id, k;
            if (scanf("%d %d", &id, &k) != 2) return 1;
            int first = -1, prev = -1;
            for (int q = 0; q < k; q++) {
                int col; if (scanf("%d", &col) != 1) return 1;
                col++;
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
