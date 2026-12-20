from pairs import *
def read(path):
    data=json.loads(Path(path).read_text())
    return {tuple(map(int,k.split(','))):list(map(tuple,v)) for k,v in data.items()}
def audit(L,fixed=True):
    assert set(L)==set(P)
    for p in P:
        check(p,L[p])
        assert len(L[p])==40
        assert Counter(tuple(sorted((u+r)%17 for u in t)) for t in L[p] for r in range(17))==Counter(T)
    if fixed:assert set(L[0,1])==set(map(tuple,D['triples']['0,1']))
    hits=Counter((x,t) for p in P for x in p for t in L[p])
    assert all(M[x].isdisjoint(edges[t]) for x,t in hits)
    print('covered',len(L),'histogram',sorted(Counter(hits.values()).items()),'excess',violations(L))
    for p,q in combinations(P,2):
        bad=set(L[p])&set(L[q])
        if set(p)&set(q) and bad:
            t=min(bad)
            print('first collision',p,q,t)
            break
    return violations(L)==0
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    print("compatible",audit(read(sys.argv[1]),"--free" not in sys.argv))
