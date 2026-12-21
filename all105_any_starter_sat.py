"""Joint lower-layer SAT model for every starter factorization at k=16."""
from collections import defaultdict
from collections import Counter
from itertools import combinations
import json
import os
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195, Glucose4
from starters import starters
from pairs import E, O, P, T, edges

S = starters(17)
M_edges = list(combinations(range(1, 17), 2))
M_edge_set = set(M_edges)

# y[i,m]: fixed-point index i is assigned starter matching m.
# z[i,e]: the chosen matching M_i contains edge e.
# x[p,t]: pair p uses residue triple t in its colour-zero table.
nvars = 0
def fresh():
    global nvars
    nvars += 1
    return nvars

y = {(i, a): fresh() for i in range(15) for a in range(len(S))}
z = {(i, e): fresh() for i in range(15) for e in M_edges}
x = {(p, t): fresh() for p in P for t in T}
order_ge = {(i, a): fresh() for i in range(15) for a in range(1, len(S))}

y_by_index = defaultdict(list)
y_by_edge = defaultdict(list)
y_by_index_edge = defaultdict(list)
for i, a in y:
    v = y[i, a]
    y_by_index[i].append(v)
    for e in S[a]:
        y_by_edge[e].append(v)
        y_by_index_edge[i, e].append(v)

x_by_pair_edge = defaultdict(list)
x_by_pair_orbit = defaultdict(list)
x_by_index_triple = defaultdict(list)
for (p, t), v in x.items():
    for e in edges[t]:
        x_by_pair_edge[p, e].append(v)
    x_by_pair_orbit[p, O[t]].append(v)
    for i in p:
        x_by_index_triple[i, t].append(v)

solver_name = os.environ.get('ERDOS835_SOLVER', 'glucose4').lower()
solver_class = {'glucose4': Glucose4, 'cadical195': Cadical195}.get(solver_name)
if solver_class is None:
    raise ValueError('ERDOS835_SOLVER must be glucose4 or cadical195')
solver = solver_class(use_timer=True)
top_id = nvars
groups = 0

def at_most_one(lits):
    global top_id, groups
    groups += 1
    if len(lits) <= 1:
        return
    cnf = CardEnc.atmost(lits=lits, bound=1, encoding=EncType.seqcounter, top_id=top_id)
    for clause in cnf.clauses:
        solver.add_clause(clause)
    top_id = cnf.nv

def exactly_one(lits):
    solver.add_clause(lits)
    at_most_one(lits)

# Select one starter for each fixed point, and partition all 120 edges of K16.
for i in range(15):
    exactly_one(y_by_index[i])
for e in M_edges:
    exactly_one(y_by_edge[e])

# The fixed-point indices are interchangeable. Relabel any solution so its
# selected starter IDs are increasing; this removes the 15! label symmetry.
for i in range(15):
    for a in range(len(S) - 1, 0, -1):
        q = order_ge[i, a]
        higher = order_ge[i, a + 1] if a + 1 < len(S) else None
        solver.add_clause([-y[i, a], q])
        if higher is None:
            solver.add_clause([-q, y[i, a]])
        else:
            solver.add_clause([-higher, q])
            solver.add_clause([-q, y[i, a], higher])
for i in range(14):
    for a in range(1, len(S)):
        solver.add_clause([-order_ge[i, a], order_ge[i + 1, a]])

# Link the selected starter to its 120 edge-membership indicators.
for (i, a), v in y.items():
    for e in S[a]:
        solver.add_clause([-v, z[i, e]])
for (i, e), v in z.items():
    solver.add_clause([-v] + y_by_index_edge[i, e])

# Each pair table covers every edge outside its two selected matchings once.
for i, j in P:
    p = (i, j)
    for e in E:
        group = list(x_by_pair_edge[p, e])
        if e in M_edge_set:
            group.extend((z[i, e], z[j, e]))
        exactly_one(group)

# Each pair table contains one triple from each translation orbit.
for p in P:
    for o in set(O.values()):
        exactly_one(x_by_pair_orbit[p, o])

# For each index and triple, use it exactly once iff it avoids that
# index's matching. The old at-most-one formulation implied the lower
# bound only through a global tight-count argument; stating it explicitly
# gives the SAT solver much stronger local propagation.
for i in range(15):
    for t in T:
        group = list(x_by_index_triple[i, t])
        group.extend(z[i, e] for e in edges[t] if e in M_edge_set)
        exactly_one(group)

print(f'starters={len(S)} primary={nvars} auxiliary={top_id-nvars} groups={groups} solver={solver_name}', flush=True)
sat = solver.solve()
print(solver_name, 'SAT' if sat else 'UNSAT', 'seconds=', solver.time(), flush=True)
if sat:
    model = set(v for v in solver.get_model() if v > 0)
    selected_m = {i: [S[a] for a in range(len(S)) if y[i, a] in model] for i in range(15)}
    assert all(len(ms) == 1 for ms in selected_m.values())
    matchings = {i: set(ms[0]) for i, ms in selected_m.items()}
    assert all(sum(e in matchings[i] for i in range(15)) == 1 for e in M_edges)
    tables = {p: [t for t in T if x[p, t] in model] for p in P}
    assert all(len(ts) == 40 and Counter(O[t] for t in ts) == Counter(set(O.values())) for ts in tables.values())
    for p, ts in tables.items():
        i, j = p
        target = Counter(E) - Counter(matchings[i]) - Counter(matchings[j])
        assert Counter(e for t in ts for e in edges[t]) == target
    for i in range(15):
        for t in T:
            hits = sum(t in tables[p] for p in P if i in p)
            allowed = not any(e in matchings[i] for e in edges[t])
            assert hits == int(allowed)
    out = {
        'matchings': {str(i): [list(e) for e in sorted(matchings[i])] for i in range(15)},
        'tables': {f'{i},{j}': [list(t) for t in tables[i, j]] for i, j in P},
    }
    Path('lower105_any_starter.json').write_text(json.dumps(out, separators=(',', ':')))
    print('model verified: 15 starters, 105 tables, 8400 saturated incidences', flush=True)
    print('wrote lower105_any_starter.json', flush=True)
solver.delete()

