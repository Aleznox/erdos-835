"""Joint SAT model for all 105 pair tables in the fixed order-17 starter."""
from collections import defaultdict
import os
from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195, Glucose4
from audit import E, M, O, P, T, allowed, edges

var = {}
by_pair = defaultdict(list)
by_incidence = defaultdict(list)
by_pair_column = defaultdict(list)
for p in P:
    for t in T:
        if not allowed(p, t):
            continue
        v = len(var) + 1
        var[p, t] = v
        by_pair[p].append((t, v))
        for i in p:
            by_incidence[i, t].append(v)
        for e in edges[t]:
            by_pair_column[p, ('e', e)].append(v)
        by_pair_column[p, ('o', O[t])].append(v)

clauses = []
amo_groups = []
def exactly_one(xs):
    if not xs:
        clauses.append([])
        return
    clauses.append(xs)
    amo_groups.append(xs)

for p in P:
    cols = [c for c in by_pair_column if c[0] == p]
    expected_edges = set(E) - M[p[0]] - M[p[1]]
    assert len(expected_edges) == 120
    assert len(cols) == 160
    for e in expected_edges:
        exactly_one(by_pair_column[p, ('e', e)])
    for o in set(O.values()):
        exactly_one(by_pair_column[p, ('o', o)])

# Every permitted (index, triple) incidence must be used exactly once.
for i in range(15):
    for t in T:
        if any(e in M[i] for e in edges[t]):
            assert not by_incidence[i, t]
        else:
            exactly_one(by_incidence[i, t])

top_id = len(var)
for xs in amo_groups:
    enc = CardEnc.atmost(lits=xs, bound=1, encoding=EncType.seqcounter, top_id=top_id)
    clauses.extend(enc.clauses)
    top_id = enc.nv

print(f'variables={len(var)} auxiliary={top_id-len(var)} clauses={len(clauses)} pairs={len(P)}', flush=True)
print(f'exactly_one_groups={len(amo_groups)} incidence_groups=8400', flush=True)
solver_name = os.environ.get('ERDOS835_SOLVER', 'glucose4').lower()
solver_class = {'glucose4': Glucose4, 'cadical195': Cadical195}.get(solver_name)
if solver_class is None:
    raise ValueError('ERDOS835_SOLVER must be glucose4 or cadical195')
with solver_class(bootstrap_with=clauses, use_timer=True) as solver:
    sat = solver.solve()
    print(solver_name, 'SAT' if sat else 'UNSAT', 'seconds=', solver.time(), flush=True)
    if sat:
        model = set(x for x in solver.get_model() if x > 0)
        selected = [(p, t) for (p, t), v in var.items() if v in model]
        assert len(selected) == 105 * 40
        print('selected=', len(selected), flush=True)

