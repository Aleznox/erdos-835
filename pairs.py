from itertools import combinations
from collections import Counter
import json,random,subprocess,sys
from pathlib import Path
C=lambda V,r:list(combinations(V,r))
P=C(range(15),2)
E=C(range(17),2)
T=C(range(17),3)
D=json.loads(Path('witness.json').read_text())
M=[set(map(tuple,m)) for m in D['edges']]
def orbit(t):
    return min(tuple(sorted((x-a)%17 for x in t)) for a in t)
O={t:orbit(t) for t in T}
edges={t:C(t,2) for t in T}
def allowed(p,t):
    i,j=p
    return (M[i]|M[j]).isdisjoint(edges[t])
def check(p,S):
    i,j=p
    assert Counter(e for t in S for e in edges[t])==Counter(set(E)-M[i]-M[j])
    assert Counter(O[t] for t in S)==Counter(set(O.values()))
def violations(L):
    counts=Counter((x,t) for p in L for t in L[p] for x in p)
    return sum(v-1 for v in counts.values())
