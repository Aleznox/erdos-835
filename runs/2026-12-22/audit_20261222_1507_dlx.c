/* DLX with dead-state memoisation test, 2026-12-22 15:07 run.
   argv[1]: 0=baseline MRV, 1=measure distinct visited states,
            2=prune exact dead states (memo).
   State = set of uncovered columns (160 bits, 3x uint64). Remaining rows
   are exactly rows whose 4 columns are all uncovered, so the uncovered
   set fully determines the subproblem: memoising dead states is sound.
   Dead insertion only after a subtree is fully explored with no solution
   found and no cap hit. Hash table stops inserting at 70% load (sound,
   just less pruning); table_full is reported. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXCOL 512
#define MAXNODE 200000
#define HCAP (1u<<22)

static int L[MAXNODE], R[MAXNODE], U[MAXNODE], D[MAXNODE], C[MAXNODE];
static int S[MAXCOL + 1], ROWID[MAXNODE];
static int nn, ncols, maxsol, mode;
static long long nodes, nodecap, distinct, dup, pruned;
static int found, capped, sol[512], depth, table_full;
static int sols[64][512], sol_len[64];
static uint64_t maskw[3];
static uint64_t htab[HCAP][3];
static unsigned char hused[HCAP];
static long long hcount;

static uint64_t splitmix(uint64_t x){
    x += 0x9e3779b97f4a7c15ULL;
    x = (x ^ (x>>30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x>>27)) * 0x94d049bb133111ebULL;
    return x ^ (x>>31);
}
static int hlookup(void){ /* 1 if present */
    uint64_t h = splitmix(maskw[0] ^ splitmix(maskw[1] ^ splitmix(maskw[2])));
    unsigned i = (unsigned)h & (HCAP-1);
    while (hused[i]) {
        if (htab[i][0]==maskw[0] && htab[i][1]==maskw[1] && htab[i][2]==maskw[2])
            return 1;
        i = (i+1) & (HCAP-1);
    }
    return 0;
}
static void hinsert(void){
    if (hcount > (long long)(HCAP*0.7)) { table_full=1; return; }
    uint64_t h = splitmix(maskw[0] ^ splitmix(maskw[1] ^ splitmix(maskw[2])));
    unsigned i = (unsigned)h & (HCAP-1);
    while (hused[i]) {
        if (htab[i][0]==maskw[0] && htab[i][1]==maskw[1] && htab[i][2]==maskw[2])
            return;
        i = (i+1) & (HCAP-1);
    }
    hused[i]=1; htab[i][0]=maskw[0]; htab[i][1]=maskw[1]; htab[i][2]=maskw[2];
    hcount++;
}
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
    if (mode == 1) {
        if (hlookup()) dup++; else { distinct++; hinsert(); }
    } else if (mode == 2) {
        if (hlookup()) { pruned++; return; }
    }
    int found_at_entry = found;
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
        if (S[j] < best) { best = S[j]; c = j; if (best == 0) break; }
    }
    if (c < 0 || best == 0) {
        if (mode == 2) hinsert();
        return;
    }
    cover(c);
    for (int r = D[c]; r != c; r = D[r]) {
        sol[depth++] = ROWID[r];
        /* clear mask bits for c and the row's other columns */
        int cols[4]; int nc = 0;
        cols[nc++] = c - 1;
        for (int j = R[r]; j != r; j = R[j]) { cover(C[j]); cols[nc++] = C[j] - 1; }
        for (int q = 0; q < nc; q++) maskw[cols[q]>>6] &= ~(1ULL << (cols[q]&63));
        search();
        for (int q = 0; q < nc; q++) maskw[cols[q]>>6] |= (1ULL << (cols[q]&63));
        for (int j = L[r]; j != r; j = L[j]) uncover(C[j]);
        depth--;
        if (capped || found >= maxsol) break;
    }
    uncover(c);
    if (mode == 2 && !capped && found == found_at_entry) hinsert();
}
int main(int argc, char **argv) {
    mode = argc > 1 ? atoi(argv[1]) : 0;
    int T;
    if (scanf("%d", &T) != 1) return 1;
    for (int t = 0; t < T; t++) {
        int nrows;
        if (scanf("%d %d %d %lld", &ncols, &nrows, &maxsol, &nodecap) != 4)
            return 1;
        if (ncols > 192) return 3;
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
        distinct = 0; dup = 0; pruned = 0; table_full = 0; hcount = 0;
        memset(hused, 0, sizeof(hused));
        maskw[0] = maskw[1] = maskw[2] = ~0ULL;
        if (ncols < 192) maskw[2] = (ncols == 128) ? 0 : ((1ULL << (ncols-128)) - 1);
        if (ncols <= 128) maskw[1] = (ncols == 64) ? 0 : ((1ULL << (ncols-64)) - 1);
        search();
        printf("RESULT %d %lld %d %lld %lld %lld %d\n",
               found, nodes, capped, distinct, dup, pruned, table_full);
        int shown = found < 64 ? found : 64;
        for (int s = 0; s < shown; s++) {
            for (int q = 0; q < sol_len[s]; q++)
                printf("%d%c", sols[s][q], q + 1 == sol_len[s] ? '\n' : ' ');
        }
        fflush(stdout);
    }
    return 0;
}
