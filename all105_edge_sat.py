"""Direct edge-variable SAT model for all 105 pair tables and all starters."""
from collections import Counter, defaultdict
from itertools import combinations
import json
import os
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195, Cadical300, Glucose4
from pairs import E, O, P, T, edges

M_edges = list(combinations(range(1, 17), 2))
M_edge_set = set(M_edges)
distance = {e: min(e[1] - e[0], 17 - (e[1] - e[0])) for e in M_edges}
nvars = 0
def fresh():
    global nvars
    nvars += 1
    return nvars

# z[i,e] says edge e belongs to starter M_i; x[p,t] chooses triple t.
z = {(i, e): fresh() for i in range(15) for e in M_edges}
x = {(p, t): fresh() for p in P for t in T}

# XOR variables used to put the 15 interchangeable matching labels in
# lexicographic order by their 120-bit edge indicators.
diff = {(i, e): fresh() for i in range(14) for e in M_edges}
mul_diff = {(h, e): fresh() for h in range(2, 17) for e in M_edges}

def scaled_edge(e, h):
    return tuple(sorted((h * e[0] % 17, h * e[1] % 17)))

x_by_pair_edge = defaultdict(list)
x_by_pair_orbit = defaultdict(list)
x_by_index_triple = defaultdict(list)
for (p, t), v in x.items():
    for e in edges[t]:
        x_by_pair_edge[p, e].append(v)
    x_by_pair_orbit[p, O[t]].append(v)
    for i in p:
        x_by_index_triple[i, t].append(v)

solver_name = os.environ.get('ERDOS835_SOLVER', 'cadical195').lower()
solver_class = {
    'glucose4': Glucose4,
    'cadical195': Cadical195,
    'cadical300': Cadical300,
}.get(solver_name)
if solver_class is None:
    raise ValueError('ERDOS835_SOLVER must be glucose4, cadical195, or cadical300')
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

# Every M_i has exactly one edge of each circular distance. Its edges are
# vertex-disjoint, hence eight selected edges cover all sixteen vertices.
for i in range(15):
    for d in range(1, 9):
        exactly_one([z[i, e] for e in M_edges if distance[e] == d])
    for v in range(1, 17):
        at_most_one([z[i, e] for e in M_edges if v in e])

# The 15 starters partition K16.
for e in M_edges:
    exactly_one([z[i, e] for i in range(15)])

# Lexicographically order the matching bit-vectors. diff[i,e] is the XOR
# of adjacent labels at e; forbidding a first difference 1,0 removes only
# permutations of the same 15 labelled matchings.
for i in range(14):
    for e in M_edges:
        a, b, d = z[i, e], z[i + 1, e], diff[i, e]
        solver.add_clause([-a, -b, -d])
        solver.add_clause([a, b, -d])
        solver.add_clause([-a, b, d])
        solver.add_clause([a, -b, d])
    for r, e in enumerate(M_edges):
        solver.add_clause([-z[i, e], z[i + 1, e]] + [diff[i, q] for q in M_edges[:r]])

# Multiplying all residues by any nonzero h preserves translation orbits
# and starter status. Normalize the least matching M_0 to the least of its
# 16 multiplier images, removing this remaining global residue symmetry.
for h in range(2, 17):
    for e in M_edges:
        a, b, d = z[0, e], z[0, scaled_edge(e, h)], mul_diff[h, e]
        solver.add_clause([-a, -b, -d])
        solver.add_clause([a, b, -d])
        solver.add_clause([-a, b, d])
        solver.add_clause([a, -b, d])
    for r, e in enumerate(M_edges):
        solver.add_clause([-z[0, e], z[0, scaled_edge(e, h)]] + [mul_diff[h, q] for q in M_edges[:r]])

# Each pair table covers precisely the edges outside its two matchings.
for i, j in P:
    p = (i, j)
    for e in E:
        group = list(x_by_pair_edge[p, e])
        if e in M_edge_set:
            group.extend((z[i, e], z[j, e]))
        exactly_one(group)

# Exactly one representative from every translation orbit per table.
for p in P:
    for o in set(O.values()):
        exactly_one(x_by_pair_orbit[p, o])

# For each index/triple, either its matching contains one edge of the
# triple, or exactly one of its 14 incident tables uses that triple.
for i in range(15):
    for t in T:
        group = list(x_by_index_triple[i, t])
        group.extend(z[i, e] for e in edges[t] if e in M_edge_set)
        exactly_one(group)

print(f'primary={nvars} auxiliary={top_id-nvars} groups={groups} solver={solver_name}', flush=True)
sat = solver.solve()
print(solver_name, 'SAT' if sat else 'UNSAT', 'seconds=', solver.time(), flush=True)
if sat:
    model = set(v for v in solver.get_model() if v > 0)
    matchings = {i: {e for e in M_edges if z[i, e] in model} for i in range(15)}
    assert all(len(matchings[i]) == 8 for i in range(15))
    assert all({distance[e] for e in matchings[i]} == set(range(1, 9)) for i in range(15))
    assert all(len({v for e in matchings[i] for v in e}) == 16 for i in range(15))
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
    out_path = os.environ.get('ERDOS835_OUTPUT', 'lower105_any_starter.json')
    Path(out_path).write_text(json.dumps(out, separators=(',', ':')))
    print('model verified: 15 starters, 105 tables, 8400 saturated incidences', flush=True)
    print('wrote', out_path, flush=True)
solver.delete()

