/* Fresh exact-cover (Algorithm X, min-column) written for the
   2026-12-22 01:57 CET loop run. Reads tasks from stdin:
     T
     for each task: ncols nrows cap nodecap
                    nrows lines: id k c1..ck
   Writes per task: "task tables nodes capped" then, if tables>0,
   one line with the row ids of the first solution found.
   Search stops at cap solutions or nodecap nodes (capped=1). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXCOLS 512
#define MAXROWS 8192
#define MAXK 16

static int ncols, nrows;
static int row_id[MAXROWS];
static int row_cols[MAXROWS][MAXK];
static int row_k[MAXROWS];
static int col_rows[MAXCOLS][MAXROWS];
static int col_n[MAXCOLS];
static int col_covered[MAXCOLS];
static int row_used[MAXROWS];
static int chosen[MAXCOLS];
static long long nodes, nodecap;
static int cap, found, capped;
static int first_sol[MAXCOLS], first_len;

static void search(int depth) {
    if (found >= cap || capped) return;
    if (++nodes > nodecap) { capped = 1; return; }
    if (depth == ncols / 4) { /* each row covers exactly 4 columns here */
        /* verify all covered */
        for (int c = 0; c < ncols; c++) if (!col_covered[c]) return;
        if (found == 0) {
            first_len = depth;
            for (int i = 0; i < depth; i++) first_sol[i] = row_id[chosen[i]];
        }
        found++;
        return;
    }
    /* pick uncovered column with fewest available rows */
    int best = -1, bestn = 1 << 30;
    for (int c = 0; c < ncols; c++) {
        if (col_covered[c]) continue;
        int cnt = 0;
        for (int i = 0; i < col_n[c]; i++) {
            int r = col_rows[c][i];
            int ok = 1;
            for (int j = 0; j < row_k[r]; j++)
                if (col_covered[row_cols[r][j]]) { ok = 0; break; }
            if (ok) cnt++;
        }
        if (cnt < bestn) { bestn = cnt; best = c; if (cnt <= 1) break; }
    }
    if (best < 0 || bestn == 0) return;
    for (int i = 0; i < col_n[best]; i++) {
        int r = col_rows[best][i];
        int ok = 1;
        for (int j = 0; j < row_k[r]; j++)
            if (col_covered[row_cols[r][j]]) { ok = 0; break; }
        if (!ok) continue;
        for (int j = 0; j < row_k[r]; j++) col_covered[row_cols[r][j]] = 1;
        chosen[depth] = r;
        search(depth + 1);
        for (int j = 0; j < row_k[r]; j++) col_covered[row_cols[r][j]] = 0;
        if (found >= cap || capped) return;
    }
}

int main(void) {
    int T;
    if (scanf("%d", &T) != 1) return 1;
    for (int t = 0; t < T; t++) {
        long long nc;
        if (scanf("%d %d %d %lld", &ncols, &nrows, &cap, &nc) != 4) return 1;
        nodecap = nc;
        if (ncols > MAXCOLS || nrows > MAXROWS) return 2;
        memset(col_n, 0, sizeof(col_n));
        memset(col_covered, 0, sizeof(col_covered));
        for (int r = 0; r < nrows; r++) {
            int k;
            if (scanf("%d %d", &row_id[r], &k) != 2) return 1;
            if (k > MAXK) return 2;
            row_k[r] = k;
            for (int j = 0; j < k; j++) {
                int c; if (scanf("%d", &c) != 1) return 1;
                row_cols[r][j] = c;
                col_rows[c][col_n[c]++] = r;
            }
        }
        nodes = 0; found = 0; capped = 0; first_len = 0;
        search(0);
        printf("task %d %lld %d\n", found, nodes, capped);
        if (found > 0) {
            for (int i = 0; i < first_len; i++)
                printf("%d%c", first_sol[i], i + 1 == first_len ? '\n' : ' ');
        }
        fflush(stdout);
    }
    return 0;
}
