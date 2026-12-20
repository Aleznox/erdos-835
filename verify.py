import json
from itertools import combinations
from pathlib import Path
from collections import Counter

def check(data):
    edges=data['edges']
    assert len(edges)==15
    all_pairs=Counter()
    for M in edges:
        assert sorted(v for e in M for v in e)==list(range(1,17))
        assert sorted(min(b-a,17-b+a) for a,b in M)==list(range(1,9))
        all_pairs.update(map(tuple,M))
    assert all_pairs==Counter(combinations(range(1,17),2))
    triples=data['triples']['0,1']
    assert len(triples)==40
    expanded=Counter()
    pairs=Counter(map(tuple,edges[0]+edges[1]))
    for T in triples:
        assert len(T)==3 and T==sorted(set(T)) and 0<=min(T)<=max(T)<17
        pairs.update(combinations(T,2))
        for c in range(17):
            expanded[tuple(sorted((v+c)%17 for v in T))]+=1
    assert expanded==Counter(combinations(range(17),3))
    assert pairs==Counter(combinations(range(17),2))
    print("OK: 120 edges, 15 starters, one pair extended, 680 translated triples")

if __name__=='__main__':
    import sys
    if not __debug__:
        raise RuntimeError("Run without -O")
    check(json.loads(Path(sys.argv[1] if len(sys.argv)>1 else 'witness.json').read_text()))
