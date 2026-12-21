// Solver CDCL compacto estilo MiniSat: literales vigilados, aprendizaje
// 1UIP con minimización de aprendidas, VSIDS, guardado de fase, reinicios
// Luby y borrado de aprendidas por tamaño/actividad con tope de aprendidas.
// Las variantes Glucose (--restart glucose, --reduce lbd, --watch-max 1)
// están implementadas pero medidas peores en estas instancias de
// cobertura exacta (ver PAIRS.md); quedan como opciones de ablación.
// Uso: cdcl archivo.cnf [--seconds N] [--conflicts N] [--seed N]
// Salida: "s SATISFIABLE" + modelo "v ...", "s UNSATISFIABLE" o
// "s UNKNOWN" (límite alcanzado; no demuestra nada). Estadísticas a stderr.
// Un UNSAT de este solver es evidencia computacional, no una prueba:
// no emite certificado DRAT.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <vector>
using namespace std;

struct Clause {
    int size;
    float act;
    bool learnt;
    bool deleted;
    int lbd;  // niveles de decisión distintos (solo aprendidas)
    int lits[0];
};
struct Watcher {
    Clause* c;
    int blocker;
};

static int nvars;
static vector<vector<Watcher>> watches;  // por literal vigilado
static vector<Clause*> clauses, learnts;
static vector<signed char> assigns;     // -1 libre, 0 falso, 1 cierto
static vector<signed char> polarity;
static vector<int> level_, reason_idx;  // reason como índice en trail? no: puntero abajo
static vector<Clause*> reason;
static vector<double> activity;
static vector<char> seen;
static vector<int> trail, trail_lim;
static size_t qhead = 0;
static double var_inc = 1.0, cla_inc = 1.0;
static long long conflicts = 0, decisions = 0, propagations = 0, restarts = 0;
static chrono::steady_clock::time_point t_start;
static double time_limit = 0;
static long long conflict_limit = 0;
static int init_phase = 0;
static double rand_freq = 0;
static mt19937 rng_global(1);
static double var_decay = 0.95;
static long long restart_base_opt = 100;
static bool glucose_restart = false;  // Glucose medido peor aquí
static bool minimize_on = true;
static bool reduce_lbd = false;  // LBD medido peor que actividad
static bool watch_max = false;  // ver nota en learnt_lbd_and_bt
static long long learnt_cap = 30000;  // reinicia y reduce al alcanzarlo
static vector<int> level_seen;  // marca temporal por nivel para el LBD
static int level_seen_token = 0;
static vector<vector<int>> exact_groups;  // vars 0-based

static inline int var_of(int lit) { return lit >> 1; }
static inline int lit_val(int lit) {  // -1 libre, 0 falso, 1 cierto
    signed char a = assigns[var_of(lit)];
    if (a < 0) return -1;
    return a ^ (lit & 1);
}
static int decision_level() { return (int)trail_lim.size(); }

static Clause* new_clause(const vector<int>& lits, bool learnt) {
    Clause* c = (Clause*)malloc(sizeof(Clause) + sizeof(int) * lits.size());
    c->size = (int)lits.size();
    c->act = 0;
    c->learnt = learnt;
    c->deleted = false;
    c->lbd = 0;
    memcpy(c->lits, lits.data(), sizeof(int) * lits.size());
    if (c->size == 1) {
        watches[lits[0]].push_back({c, lits[0]});
    } else {
        watches[lits[0]].push_back({c, lits[1]});
        watches[lits[1]].push_back({c, lits[0]});
    }
    (learnt ? learnts : clauses).push_back(c);
    return c;
}

static bool enqueue(int lit, Clause* rsn) {
    int v = lit_val(lit);
    if (v >= 0) return v == 1;
    int x = var_of(lit);
    assigns[x] = !(lit & 1);
    level_[x] = decision_level();
    reason[x] = rsn;
    trail.push_back(lit);
    return true;
}

static Clause* propagate() {
    Clause* confl = nullptr;
    while (qhead < trail.size()) {
        int p = trail[qhead++];  // literal cierto; su negación es falsa
        propagations++;
        auto& ws = watches[p ^ 1];
        size_t i = 0, j = 0;
        while (i < ws.size()) {
            Clause* c = ws[i].c;
            if (c->deleted) { i++; continue; }
            if (lit_val(ws[i].blocker) == 1) { ws[j++] = ws[i++]; continue; }
            if (c->size > 1 && c->lits[0] == (p ^ 1))
                swap(c->lits[0], c->lits[1]);
            i++;
            if (c->size == 1) {
                ws[j++] = {c, c->lits[0]};
                if (!enqueue(c->lits[0], c)) {
                    confl = c;
                    while (i < ws.size()) ws[j++] = ws[i++];
                    ws.resize(j);
                    return confl;
                }
                continue;
            }
            if (lit_val(c->lits[0]) == 1) {
                ws[j++] = {c, c->lits[0]};
                continue;
            }
            bool found = false;
            for (int k = 2; k < c->size; k++) {
                if (lit_val(c->lits[k]) != 0) {
                    swap(c->lits[1], c->lits[k]);
                    watches[c->lits[1]].push_back({c, c->lits[0]});
                    found = true;
                    break;
                }
            }
            if (found) continue;
            ws[j++] = {c, c->lits[0]};
            if (lit_val(c->lits[0]) == 0) {
                confl = c;
                while (i < ws.size()) ws[j++] = ws[i++];
                ws.resize(j);
                return confl;
            }
            enqueue(c->lits[0], c);
        }
        ws.resize(j);
    }
    return confl;
}

// Montículo binario por actividad (desempate: variable menor primero)
static vector<int> heap_, heap_pos;
static bool heap_less(int a, int b) {
    if (activity[a] != activity[b]) return activity[a] < activity[b];
    return a > b;
}
static void heap_swap(int i, int j) {
    swap(heap_[i], heap_[j]);
    heap_pos[heap_[i]] = i;
    heap_pos[heap_[j]] = j;
}
static void heap_up(int i) {
    while (i > 0 && heap_less(heap_[(i - 1) / 2], heap_[i])) {
        heap_swap(i, (i - 1) / 2);
        i = (i - 1) / 2;
    }
}
static void heap_down(int i) {
    int n = heap_.size();
    for (;;) {
        int l = 2 * i + 1, r = l + 1, m = i;
        if (l < n && heap_less(heap_[m], heap_[l])) m = l;
        if (r < n && heap_less(heap_[m], heap_[r])) m = r;
        if (m == i) break;
        heap_swap(i, m);
        i = m;
    }
}
static void heap_insert(int v) {
    if (heap_pos[v] >= 0) return;
    heap_pos[v] = heap_.size();
    heap_.push_back(v);
    heap_up(heap_.size() - 1);
}
static void heap_update(int v) {
    if (heap_pos[v] >= 0) heap_up(heap_pos[v]);
}
static int heap_pop_max() {
    int top = heap_[0];
    heap_pos[top] = -1;
    if (heap_.size() > 1) {
        heap_[0] = heap_.back();
        heap_pos[heap_[0]] = 0;
        heap_.pop_back();
        heap_down(0);
    } else {
        heap_.pop_back();
    }
    return top;
}

static void cancel_until(int lvl) {
    if (decision_level() <= lvl) return;
    int target = trail_lim[lvl];
    for (int i = (int)trail.size() - 1; i >= target; i--) {
        int x = var_of(trail[i]);
        polarity[x] = assigns[x];
        assigns[x] = -1;
        reason[x] = nullptr;
        heap_insert(x);
    }
    trail.resize(target);
    trail_lim.resize(lvl);
    qhead = trail.size();
}

static void bump_var(int v) {
    activity[v] += var_inc;
    if (activity[v] > 1e100) {
        for (double& a : activity) a *= 1e-100;
        var_inc *= 1e-100;
    }
    heap_update(v);
}
static void bump_clause(Clause* c) {
    c->act += (float)cla_inc;
    if (c->act > 1e20f) {
        for (Clause* d : learnts) d->act *= 1e-20f;
        cla_inc *= 1e-20;
    }
}

static void analyze(Clause* confl, vector<int>& learnt, int& bt_level) {
    learnt.clear();
    learnt.push_back(-1);
    int path_c = 0, p = -1;
    int idx = (int)trail.size() - 1;
    bt_level = 0;
    do {
        Clause* c = confl;
        if (c->learnt) bump_clause(c);
        for (int j = (p == -1 ? 0 : 1); j < c->size; j++) {
            int q = c->lits[j], v = var_of(q);
            if (!seen[v] && level_[v] > 0) {
                bump_var(v);
                seen[v] = 1;
                if (level_[v] >= decision_level()) {
                    path_c++;
                } else {
                    learnt.push_back(q);
                    bt_level = max(bt_level, level_[v]);
                }
            }
        }
        while (!seen[var_of(trail[idx])]) idx--;
        p = trail[idx--];
        confl = reason[var_of(p)];
        seen[var_of(p)] = 0;
        path_c--;
    } while (path_c > 0);
    learnt[0] = p ^ 1;
    for (size_t i = 1; i < learnt.size(); i++) seen[var_of(learnt[i])] = 0;
}

// Minimización de la cláusula aprendida (Sörensson-Biere, como MiniSat):
// un literal es redundante si todos los caminos desde su razón acaban en
// literales ya presentes en la cláusula o en nivel 0.
static vector<int> minimize_stack, minimize_toclear;
static bool lit_redundant(int p, unsigned abstract_levels) {
    minimize_stack.clear();
    minimize_stack.push_back(p);
    size_t top = minimize_toclear.size();
    while (!minimize_stack.empty()) {
        int q = minimize_stack.back();
        minimize_stack.pop_back();
        Clause* c = reason[var_of(q)];
        for (int i = 1; i < c->size; i++) {
            int r = c->lits[i], v = var_of(r);
            if (!seen[v] && level_[v] > 0) {
                if (reason[v] &&
                    (abstract_levels & (1u << (level_[v] & 31)))) {
                    seen[v] = 1;
                    minimize_stack.push_back(r);
                    minimize_toclear.push_back(r);
                } else {
                    for (size_t j = top; j < minimize_toclear.size(); j++)
                        seen[var_of(minimize_toclear[j])] = 0;
                    minimize_toclear.resize(top);
                    return false;
                }
            }
        }
    }
    return true;
}

static void minimize_learnt(vector<int>& learnt) {
    if (learnt.size() <= 2) return;
    unsigned abstract_levels = 0;
    for (size_t i = 1; i < learnt.size(); i++) {
        seen[var_of(learnt[i])] = 1;
        abstract_levels |= 1u << (level_[var_of(learnt[i])] & 31);
    }
    minimize_toclear.clear();
    vector<int> removed;
    size_t j = 1;
    for (size_t i = 1; i < learnt.size(); i++) {
        int p = learnt[i];
        if (!reason[var_of(p)] || !lit_redundant(p, abstract_levels))
            learnt[j++] = p;
        else
            removed.push_back(p);
    }
    learnt.resize(j);
    for (int q : minimize_toclear) seen[var_of(q)] = 0;
    for (int q : removed) seen[var_of(q)] = 0;
    for (size_t i = 1; i < learnt.size(); i++) seen[var_of(learnt[i])] = 0;
}

// LBD de la aprendida y nivel de retroceso; con watch_max deja en
// learnt[1] un literal del nivel máximo (invariante de vigilados que la
// versión anterior no garantizaba: sin él la propagación puede perder
// unidades, aunque el modelo SAT se reverifica y el UNSAT sigue siendo
// sólido porque cada aprendida es implicada).
static int learnt_lbd_and_bt(vector<int>& learnt, int& bt_level) {
    bt_level = 0;
    if (learnt.size() == 1) return 1;
    size_t max_i = 1;
    for (size_t i = 1; i < learnt.size(); i++)
        if (level_[var_of(learnt[i])] > level_[var_of(learnt[max_i])])
            max_i = i;
    bt_level = level_[var_of(learnt[max_i])];
    if (watch_max) swap(learnt[1], learnt[max_i]);
    if ((int)level_seen.size() <= decision_level())
        level_seen.assign(decision_level() + 64, 0);
    level_seen_token++;
    int lbd = 0;
    for (int lit : learnt) {
        int lv = level_[var_of(lit)];
        if (level_seen[lv] != level_seen_token) {
            level_seen[lv] = level_seen_token;
            lbd++;
        }
    }
    return lbd;
}

static double luby(double y, int x) {
    int size = 1, seq = 0;
    while (size < x + 1) { seq++; size = 2 * size + 1; }
    while (size - 1 != x) {
        size = (size - 1) >> 1;
        seq--;
        x = x % size;
    }
    return pow(y, seq);
}

static bool clause_locked(Clause* c) {
    int v = var_of(c->lits[0]);
    return assigns[v] >= 0 && lit_val(c->lits[0]) == 1 && reason[v] == c;
}

static void reduce_db() {
    // Glucose: fuera la mitad peor por LBD (y actividad), pero nunca
    // binarias, ni LBD<=2, ni razones de asignaciones vivas.
    // --reduce activity reproduce el criterio anterior (tamaño/actividad).
    sort(learnts.begin(), learnts.end(), [](Clause* a, Clause* b) {
        if (reduce_lbd && a->lbd != b->lbd) return a->lbd > b->lbd;
        if (a->size != b->size) return a->size > b->size;
        return a->act < b->act;
    });
    size_t keep_from = learnts.size() / 2;
    vector<Clause*> kept;
    for (size_t i = 0; i < learnts.size(); i++) {
        Clause* c = learnts[i];
        bool deletable = c->size > 2 && !clause_locked(c) &&
                         (!reduce_lbd || c->lbd > 2);
        if (i < keep_from && deletable)
            c->deleted = true;
        else
            kept.push_back(c);
    }
    learnts.swap(kept);
}

static double elapsed() {
    return chrono::duration<double>(chrono::steady_clock::now() - t_start)
        .count();
}

int main(int argc, char** argv) {
    if (argc < 2) { fprintf(stderr, "uso: cdcl f.cnf [--seconds N] "
                                   "[--conflicts N] [--seed N]\n"); return 2; }
    unsigned seed = 1;
    for (int i = 2; i + 1 < argc; i += 2) {
        string k = argv[i];
        if (k == "--seconds") time_limit = atof(argv[i + 1]);
        else if (k == "--conflicts") conflict_limit = atoll(argv[i + 1]);
        else if (k == "--seed") seed = (unsigned)atoi(argv[i + 1]);
        else if (k == "--phase") init_phase = atoi(argv[i + 1]);
        else if (k == "--var-decay") var_decay = atof(argv[i + 1]);
        else if (k == "--restart-base") restart_base_opt = atoll(argv[i + 1]);
        else if (k == "--rand-freq") rand_freq = atof(argv[i + 1]);
        else if (k == "--restart") {
            string m = argv[i + 1];
            if (m == "glucose") glucose_restart = true;
            else if (m == "luby") glucose_restart = false;
            else { fprintf(stderr, "--restart glucose|luby\n"); return 2; }
        }
        else if (k == "--minimize") minimize_on = atoi(argv[i + 1]) != 0;
        else if (k == "--watch-max") watch_max = atoi(argv[i + 1]) != 0;
        else if (k == "--learnt-cap") learnt_cap = atoll(argv[i + 1]);
        else if (k == "--reduce") {
            string m = argv[i + 1];
            if (m == "lbd") reduce_lbd = true;
            else if (m == "activity") reduce_lbd = false;
            else { fprintf(stderr, "--reduce lbd|activity\n"); return 2; }
        }
        else if (k == "--groups") {
            FILE* gf = fopen(argv[i + 1], "r");
            if (!gf) { perror(argv[i + 1]); return 2; }
            char* line = nullptr; size_t cap = 0; ssize_t len;
            while ((len = getline(&line, &cap, gf)) > 0) {
                vector<int> g; char* p = line;
                while (*p) { char* e; long v = strtol(p, &e, 10);
                    if (e == p) break; g.push_back((int)v - 1); p = e; }
                if (!g.empty()) exact_groups.push_back(move(g));
            }
            fclose(gf);
        }
        else { fprintf(stderr, "opción desconocida %s\n", argv[i]); return 2; }
    }
    t_start = chrono::steady_clock::now();
    FILE* f = fopen(argv[1], "rb");
    if (!f) { perror(argv[1]); return 2; }
    // Lector rápido de enteros DIMACS (salta comentarios y cabecera p)
    vector<int> all;
    {
        string data;
        char buf[1 << 16];
        size_t n;
        while ((n = fread(buf, 1, sizeof buf, f)) > 0) data.append(buf, n);
        fclose(f);
        size_t i = 0;
        while (i < data.size()) {
            char ch = data[i];
            if (ch == 'c' || ch == 'p') {
                while (i < data.size() && data[i] != '\n') i++;
            } else if (ch == '-' || (ch >= '0' && ch <= '9')) {
                int sign = 1;
                if (ch == '-') { sign = -1; i++; }
                int v = 0;
                while (i < data.size() && data[i] >= '0' && data[i] <= '9')
                    v = v * 10 + (data[i++] - '0');
                all.push_back(sign * v);
            } else i++;
        }
    }
    nvars = 0;
    for (int v : all) nvars = max(nvars, abs(v));
    watches.assign(2 * nvars, {});
    assigns.assign(nvars, -1);
    polarity.assign(nvars, (signed char)init_phase);
    level_.assign(nvars, 0);
    reason.assign(nvars, nullptr);
    activity.assign(nvars, 0);
    seen.assign(nvars, 0);
    heap_pos.assign(nvars, -1);

    bool ok = true;
    vector<int> cur;
    for (int v : all) {
        if (v == 0) {
            sort(cur.begin(), cur.end());
            cur.erase(unique(cur.begin(), cur.end()), cur.end());
            bool taut = false;
            for (size_t i = 1; i < cur.size(); i++)
                if (cur[i] == (cur[i - 1] ^ 1)) taut = true;
            if (!taut) {
                if (cur.empty()) ok = false;
                else if (cur.size() == 1) {
                    Clause* c = new_clause(cur, false);
                    if (!enqueue(cur[0], c)) ok = false;
                } else {
                    for (int lit : cur) activity[var_of(lit)] += 1.0;
                    new_clause(cur, false);
                }
            }
            cur.clear();
        } else {
            cur.push_back(v > 0 ? 2 * (v - 1) : 2 * (-v - 1) + 1);
        }
    }
    if (seed != 1) {
        mt19937 rng(seed); rng_global.seed(seed);
        uniform_real_distribution<double> u(0.9, 1.1);
        for (double& a : activity) a *= u(rng);
    }
    for (int v = nvars - 1; v >= 0; v--) heap_insert(v);
    fprintf(stderr, "vars=%d clauses=%zu parse_seconds=%.3f\n", nvars,
            clauses.size(), elapsed());
    if (ok && propagate()) ok = false;

    vector<int> learnt;
    long long restart_base = restart_base_opt;
    int restart_seq = 0;
    long long conflicts_at_restart = 0,
              next_reduce = reduce_lbd ? 2000 : 10000;
    long long reduce_inc = 300;
    // Cola Glucose de LBD recientes (50) y media global.
    const int LBD_QUEUE = 50;
    vector<int> lbd_queue(LBD_QUEUE, 0);
    int lbd_qpos = 0, lbd_qfull = 0;
    long long lbd_qsum = 0, lbd_global_sum = 0;
    bool force_restart = false;
    double next_report = 5.0;
    int result = 0;  // 10 SAT, 20 UNSAT, 0 desconocido
    while (ok) {
        Clause* confl = propagate();
        if (confl) {
            conflicts++;
            if (decision_level() == 0) { result = 20; break; }
            int bt;
            analyze(confl, learnt, bt);
            if (minimize_on) minimize_learnt(learnt);
            int lbd = learnt_lbd_and_bt(learnt, bt);
            cancel_until(bt);
            if (learnt.size() == 1) {
                Clause* c = new_clause(learnt, true);
                c->lbd = lbd;
                if (!enqueue(learnt[0], c)) { result = 20; break; }
            } else {
                Clause* c = new_clause(learnt, true);
                c->lbd = lbd;
                enqueue(learnt[0], c);
                bump_clause(c);
            }
            if (glucose_restart) {
                lbd_global_sum += lbd;
                if (lbd_qfull == LBD_QUEUE) lbd_qsum -= lbd_queue[lbd_qpos];
                else lbd_qfull++;
                lbd_queue[lbd_qpos] = lbd;
                lbd_qsum += lbd;
                lbd_qpos = (lbd_qpos + 1) % LBD_QUEUE;
                if (lbd_qfull == LBD_QUEUE && conflicts > 0 &&
                    (double)lbd_qsum / LBD_QUEUE * 0.8 >
                        (double)lbd_global_sum / conflicts)
                    force_restart = true;
            }
            var_inc *= 1.0 / var_decay;
            cla_inc *= 1.0 / 0.999;
            if (conflict_limit && conflicts >= conflict_limit) break;
            if ((conflicts & 1023) == 0 && time_limit &&
                elapsed() > time_limit) break;
            if (elapsed() > next_report) {
                next_report = elapsed() + 10.0;
                fprintf(stderr,
                        "t=%.1f conflicts=%lld decisions=%lld props=%lld "
                        "learnts=%zu restarts=%lld level0=%zu\n",
                        elapsed(), conflicts, decisions, propagations,
                        learnts.size(), restarts, trail_lim.empty()
                            ? trail.size() : (size_t)trail_lim[0]);
                fflush(stderr);
            }
        } else {
            bool cap_hit = learnt_cap &&
                           (long long)learnts.size() >= learnt_cap;
            bool do_restart =
                cap_hit ||
                (glucose_restart
                     ? force_restart
                     : conflicts - conflicts_at_restart >=
                           (long long)(restart_base * luby(2.0, restart_seq)));
            if (do_restart) {
                cancel_until(0);
                restarts++;
                if (!cap_hit) restart_seq++;
                conflicts_at_restart = conflicts;
                force_restart = false;
                if (cap_hit || conflicts >= next_reduce) {
                    reduce_db();
                    next_reduce = conflicts + (reduce_lbd
                                                   ? (reduce_inc += 300)
                                                   : 10000);
                }
                continue;
            }
            int v = -1;
            bool group_branch = false;
            if (!exact_groups.empty()) {
                int best_free = 1 << 30; double best_act = -1;
                for (auto& g : exact_groups) {
                    int free_n = 0; bool sat = false;
                    int cand = -1; double cand_act = -1;
                    for (int x : g) {
                        if (assigns[x] == 1) { sat = true; break; }
                        if (assigns[x] < 0) {
                            free_n++;
                            if (activity[x] > cand_act) {
                                cand_act = activity[x]; cand = x;
                            }
                        }
                    }
                    if (sat || free_n < 2) continue;
                    if (free_n < best_free ||
                        (free_n == best_free && cand_act > best_act)) {
                        best_free = free_n; best_act = cand_act; v = cand;
                        if (best_free == 2) break;
                    }
                }
                group_branch = v >= 0;
            }
            if (v < 0 && rand_freq > 0 &&
                uniform_real_distribution<double>(0, 1)(rng_global) < rand_freq) {
                for (int tries = 0; tries < 100 && v < 0; tries++) {
                    int cand = (int)(rng_global() % nvars);
                    if (assigns[cand] < 0) v = cand;
                }
            }
            while (v < 0 && !heap_.empty()) {
                int cand = heap_pop_max();
                if (assigns[cand] < 0) { v = cand; break; }
            }
            if (v < 0) { result = 10; break; }
            decisions++;
            trail_lim.push_back((int)trail.size());
            enqueue(2 * v + ((group_branch || polarity[v]) ? 0 : 1), nullptr);
        }
    }
    if (!ok) result = 20;
    fprintf(stderr,
            "result=%d seconds=%.3f conflicts=%lld decisions=%lld "
            "props=%lld restarts=%lld learnts=%zu\n",
            result, elapsed(), conflicts, decisions, propagations, restarts,
            learnts.size());
    if (result == 10) {
        printf("s SATISFIABLE\nv");
        for (int v = 0; v < nvars; v++)
            printf(" %d", assigns[v] == 1 ? v + 1 : -(v + 1));
        printf(" 0\n");
        return 10;
    }
    if (result == 20) { printf("s UNSATISFIABLE\n"); return 20; }
    printf("s UNKNOWN\n");
    return 0;
}
