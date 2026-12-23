"""Run without -O after python mixed.py 16. Use only locally generated pickle files."""
from collections import defaultdict,deque
from math import factorial,prod
import pickle
with open('mixed16.pkl','rb') as f:meta,eq=pickle.load(f)
seed={bytes.fromhex(t):int(x) for t,x in map(str.split,open('mixed_seed.txt'))}
v={j:seed[t] for j,((l,d),s,t) in meta.items() if not l}
assert len(v)==len(seed)==121
adj=defaultdict(list)
queue=deque()
for row,b in eq:
    missing=[j for j,a in row if j not in v]
    if len(missing)==1:queue.append((row,b))
    for j in missing:adj[j].append((row,b))
while queue:
    row,b=queue.popleft()
    missing=[(j,a) for j,a in row if j not in v]
    if len(missing)!=1:continue
    j,a=missing[0]
    v[j]=(b-sum(c*v.get(i,0) for i,c in row))//a
    queue.extend(adj.pop(j))
assert len(v)==len(meta)==306545 and len(eq)==2284373
for j,(_,s,t) in meta.items():
    assert 0<v[j]<=factorial(32)//prod(map(factorial,t))
    assert v[j]%s==0
for row,b in eq:assert sum(a*v[j] for j,a in row)==b
print(len(v),len(eq),min(v.values()))

from fractions import Fraction as F
peak=max(F(v[j]*prod(map(factorial,t)),factorial(32)) for j,(_,s,t) in meta.items())
assert peak<F(1,25000)
assert F(1,300)-2*F(1,3315)-8*peak>0
print("Maximum normalized two-orientation count",peak)
