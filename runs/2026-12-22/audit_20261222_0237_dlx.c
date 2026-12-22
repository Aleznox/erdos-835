/* Exact cover solver written for the 2026-12-22 02:27 run.
   Input (stdin): T tasks; per task: ncols nrows maxsol nodecap,
   then nrows lines: rowid k c1..ck.
   Output per task: "R found nodes capped" then one line per solution
   with the chosen row ids. Column choice: uncovered column with the
   fewest remaining rows (ties: lowest index). nodes = search calls. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXN 200000
static int L[MAXN], R[MAXN], U[MAXN], D[MAXN], C[MAXN], SZ[MAXN], ROWID[MAXN];
static int nnodes, ncols;
static long long nodes, nodecap;
static int maxsol, found, capped, depth;
static int solrows[512];
static int sols[64][512]; static int solen[64];

static void cover(int c){
    L[R[c]] = L[c]; R[L[c]] = R[c];
    for(int i = D[c]; i != c; i = D[i])
        for(int j = R[i]; j != i; j = R[j]){
            U[D[j]] = U[j]; D[U[j]] = D[j]; SZ[C[j]]--;
        }
}
static void uncover(int c){
    for(int i = U[c]; i != c; i = U[i])
        for(int j = L[i]; j != i; j = L[j]){
            SZ[C[j]]++; U[D[j]] = j; D[U[j]] = j;
        }
    L[R[c]] = c; R[L[c]] = c;
}
static void search(void){
    if(capped || found >= maxsol) return;
    nodes++;
    if(nodes > nodecap){ capped = 1; return; }
    if(R[0] == 0){
        if(found < 64){
            solen[found] = depth;
            memcpy(sols[found], solrows, depth * sizeof(int));
        }
        found++;
        return;
    }
    int c = -1, best = 1 << 30;
    for(int j = R[0]; j != 0; j = R[j])
        if(SZ[j] < best){ best = SZ[j]; c = j; if(best == 0) break; }
    if(best == 0) return;
    cover(c);
    for(int r = D[c]; r != c && !capped && found < maxsol; r = D[r]){
        solrows[depth++] = ROWID[r];
        for(int j = R[r]; j != r; j = R[j]) cover(C[j]);
        search();
        for(int j = L[r]; j != r; j = L[j]) uncover(C[j]);
        depth--;
    }
    uncover(c);
}
int main(void){
    int T;
    if(scanf("%d", &T) != 1) return 1;
    for(int t = 0; t < T; t++){
        int nrows;
        long long cap;
        if(scanf("%d %d %d %lld", &ncols, &nrows, &maxsol, &cap) != 4) return 1;
        nodecap = cap;
        nnodes = ncols + 1;
        for(int i = 0; i <= ncols; i++){
            L[i] = i - 1; R[i] = i + 1; U[i] = D[i] = i; C[i] = i; SZ[i] = 0;
        }
        L[0] = ncols; R[ncols] = 0;
        for(int r = 0; r < nrows; r++){
            int id, k;
            if(scanf("%d %d", &id, &k) != 2) return 1;
            int first = -1, prev = -1;
            for(int q = 0; q < k; q++){
                int col; if(scanf("%d", &col) != 1) return 1;
                int node = nnodes++, c = col + 1;
                C[node] = c; ROWID[node] = id;
                U[node] = U[c]; D[node] = c; D[U[c]] = node; U[c] = node;
                SZ[c]++;
                if(first < 0){ first = node; L[node] = R[node] = node; }
                else{
                    L[node] = prev; R[node] = first;
                    R[prev] = node; L[first] = node;
                }
                prev = node;
            }
        }
        nodes = 0; found = 0; capped = 0; depth = 0;
        search();
        printf("R %d %lld %d\n", found, nodes, capped);
        int shown = found < 64 ? found : 64;
        for(int s = 0; s < shown; s++){
            for(int i = 0; i < solen[s]; i++)
                printf("%d%c", sols[s][i], i + 1 == solen[s] ? '\n' : ' ');
            if(solen[s] == 0) printf("\n");
        }
        fflush(stdout);
    }
    return 0;
}
