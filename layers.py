from starters import starters
from itertools import combinations
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool

def solve(rows):
    cols={}
    ids=IDPool()
    with Solver(name='cadical195') as s:
        for i,row in enumerate(rows):
            for c in row:
                cols.setdefault(c,[]).append(ids.id(i))
        for c in cols.values():
            s.add_clause(c)
            s.append_formula(CardEnc.atmost(c,1,vpool=ids,encoding=EncType.seqcounter).clauses)
        if s.solve():
            out=[ids.obj(x) for x in s.get_model() if x>0 and ids.obj(x)!=None]
            assert len(cols)==sum(len(rows[i]) for i in out)==len(set().union(*(set(rows[i]) for i in out)))
            return out
def orbit(T):
    return min(tuple(sorted((v-a)%17 for v in T)) for a in T)

def triples(A,B):
    avoid=set(A+B)
    rows=[]
    for T in combinations(range(17),3):
        e=list(combinations(T,2))
        if not avoid.intersection(e):
            rows.append(e+[orbit(T)])
    assert len(set().union(*map(set,rows)))==160
    sol=solve(rows)
    if sol is not None:
        return [sorted(set().union(*rows[i][:3])) for i in sol]


if __name__=='__main__':
    import json
    from pathlib import Path
    from verify import check
    S=starters(17)
    assert len(S)==3857
    I=solve(S)
    edges=[S[i] for i in I]
    result={'edges':edges,'triples':{'0,1':triples(*edges[:2])}}
    data=json.dumps(result)
    check(json.loads(data))
    Path('regenerated.json').write_text(data+'\n')
