/* Own DLX exact-cover solver for central+neighbour tables (21:37 run).
   Input file: first line T; per task: central alt nforbidden f1..fn
   Output per task: alt found(0/1) nodes [40 triple indices if found]
   Definitions: starters = matchings of {1..16} with distances 1..8 once,
   generated smallest-free-vertex, partner increasing (same order as the
   Python driver, which reverifies every returned table). Triples are
   lexicographic combinations of 0..16. Columns: 120 edges outside both
   matchings + 40 translation orbits. Rows: candidate triples avoiding
   forbidden triples and both matchings. Cap 1 solution. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int starters[3857][8][2], nstart;
static int cur_edges[8][2];
static void gen(int *freev, int nfree, int used_dist, int depth) {
    if (nfree == 0) { memcpy(starters[nstart++], cur_edges, sizeof cur_edges); return; }
    int v = freev[0];
    for (int i = 1; i < nfree; i++) {
        int u = freev[i];
        int d = (u - v) % 17; if (d < 0) d += 17; if (d > 8) d = 17 - d;
        if (used_dist & (1 << d)) continue;
        int rest[16], rn = 0;
        for (int j = 1; j < nfree; j++) if (j != i) rest[rn++] = freev[j];
        cur_edges[depth][0] = v; cur_edges[depth][1] = u;
        gen(rest, rn, used_dist | (1 << d), depth + 1);
    }
}
static int edge_id[17][17];
static int triples[680][3], triple_orbit[680];
static int cmp3(const void *a, const void *b) {
    const int *x = a, *y = b;
    for (int i = 0; i < 3; i++) if (x[i] != y[i]) return x[i] - y[i];
    return 0;
}
static void build_defs(void) {
    int freev[16]; for (int i = 0; i < 16; i++) freev[i] = i + 1;
    gen(freev, 16, 0, 0);
    int id = 0;
    for (int i = 0; i < 17; i++) for (int j = i + 1; j < 17; j++) edge_id[i][j] = edge_id[j][i] = id++;
    int t = 0;
    for (int i = 0; i < 17; i++) for (int j = i + 1; j < 17; j++) for (int k = j + 1; k < 17; k++) {
        triples[t][0] = i; triples[t][1] = j; triples[t][2] = k; t++;
    }
    /* orbit id by canonical rotation, ids in sorted canonical order */
    static int canon[680][3];
    for (int i = 0; i < 680; i++) {
        int best[3] = {99, 99, 99};
        for (int s = 0; s < 17; s++) {
            int r[3] = {(triples[i][0]+s)%17, (triples[i][1]+s)%17, (triples[i][2]+s)%17};
            qsort(r, 3, sizeof(int), cmp3);
            if (cmp3(r, best) < 0) memcpy(best, r, sizeof best);
        }
        memcpy(canon[i], best, sizeof best);
    }
    static int uniq[680][3]; int nu = 0;
    for (int i = 0; i < 680; i++) {
        int found = -1;
        for (int j = 0; j < nu; j++) if (!cmp3(canon[i], uniq[j])) { found = j; break; }
        if (found < 0) { memcpy(uniq[nu], canon[i], sizeof uniq[0]); found = nu++; }
        triple_orbit[i] = found; /* temporary, remapped below */
    }
    /* sort uniq and remap so ids match Python sorted-orbit order (not
       required for correctness, only for comparability) */
    static int order[40];
    for (int i = 0; i < nu; i++) order[i] = i;
    for (int i = 0; i < nu; i++) for (int j = i + 1; j < nu; j++)
        if (cmp3(uniq[order[j]], uniq[order[i]]) < 0) { int tmp = order[i]; order[i] = order[j]; order[j] = tmp; }
    static int remap[40];
    for (int i = 0; i < nu; i++) remap[order[i]] = i;
    for (int i = 0; i < 680; i++) triple_orbit[i] = remap[triple_orbit[i]];
    fprintf(stderr, "starters=%d orbits=%d\n", nstart, nu);
}

/* DLX */
#define MAXN (161 + 680 * 4)
static int L[MAXN], R[MAXN], U[MAXN], D[MAXN], C[MAXN], S[161], ROW[MAXN];
static int solution[40], nsol;
static long nodes;
static void cover(int c) {
    L[R[c]] = L[c]; R[L[c]] = R[c];
    for (int i = D[c]; i != c; i = D[i])
        for (int j = R[i]; j != i; j = R[j]) { U[D[j]] = U[j]; D[U[j]] = D[j]; S[C[j]]--; }
}
static void uncover(int c) {
    for (int i = U[c]; i != c; i = U[i])
        for (int j = L[i]; j != i; j = L[j]) { S[C[j]]++; U[D[j]] = j; D[U[j]] = j; }
    L[R[c]] = c; R[L[c]] = c;
}
static int search(int k) {
    nodes++;
    if (R[0] == 0) { nsol = k; return 1; }
    int c = R[0];
    for (int j = R[c]; j != 0; j = R[j]) if (S[j] < S[c]) c = j;
    if (S[c] == 0) return 0;
    cover(c);
    for (int r = D[c]; r != c; r = D[r]) {
        solution[k] = ROW[r];
        for (int j = R[r]; j != r; j = R[j]) cover(C[j]);
        if (search(k + 1)) return 1;
        for (int j = L[r]; j != r; j = L[j]) uncover(C[j]);
    }
    uncover(c);
    return 0;
}
static int solve(int central, int alt, char *forbidden) {
    char banned[136] = {0};
    for (int i = 0; i < 8; i++) {
        banned[edge_id[starters[central][i][0]][starters[central][i][1]]] = 1;
        banned[edge_id[starters[alt][i][0]][starters[alt][i][1]]] = 1;
    }
    int col_of_edge[136], ncol = 0;
    for (int e = 0; e < 136; e++) col_of_edge[e] = banned[e] ? -1 : ncol++;
    /* headers 0=root, 1..160 columns */
    for (int i = 0; i <= 160; i++) {
        L[i] = i - 1; R[i] = i + 1; U[i] = D[i] = i; C[i] = i; S[i] = 0;
    }
    L[0] = 160; R[160] = 0;
    int n = 161;
    for (int t = 0; t < 680; t++) {
        if (forbidden[t]) continue;
        int cols[4], ok = 1;
        for (int i = 0; i < 3; i++) {
            int e = edge_id[triples[t][i]][triples[t][(i + 1) % 3]];
            if (banned[e]) { ok = 0; break; }
            cols[i] = col_of_edge[e] + 1;
        }
        if (!ok) continue;
        cols[3] = 120 + triple_orbit[t] + 1;
        int first = n;
        for (int i = 0; i < 4; i++) {
            int c = cols[i];
            C[n] = c; ROW[n] = t;
            U[n] = U[c]; D[n] = c; D[U[c]] = n; U[c] = n; S[c]++;
            L[n] = n - 1; R[n] = n + 1;
            n++;
        }
        L[first] = n - 1; R[n - 1] = first;
    }
    nodes = 0; nsol = 0;
    return search(0);
}
int main(int argc, char **argv) {
    build_defs();
    FILE *in = fopen(argv[1], "r"), *out = fopen(argv[2], "w");
    int T; if (fscanf(in, "%d", &T) != 1) return 1;
    for (int i = 0; i < T; i++) {
        int central, alt, nf;
        if (fscanf(in, "%d %d %d", &central, &alt, &nf) != 3) return 1;
        char forbidden[680] = {0};
        for (int j = 0; j < nf; j++) { int f; if (fscanf(in, "%d", &f) != 1) return 1; forbidden[f] = 1; }
        int found = solve(central, alt, forbidden);
        fprintf(out, "%d %d %ld", alt, found, nodes);
        if (found) {
            /* sort solution */
            for (int a = 0; a < nsol; a++) for (int b = a + 1; b < nsol; b++)
                if (solution[b] < solution[a]) { int tmp = solution[a]; solution[a] = solution[b]; solution[b] = tmp; }
            for (int a = 0; a < nsol; a++) fprintf(out, " %d", solution[a]);
        }
        fprintf(out, "\n");
    }
    fclose(in); fclose(out);
    return 0;
}
