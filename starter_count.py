"""Burnside count for unordered pairs of compatible starters modulo multipliers."""
from starters import starters
from itertools import combinations
def scale(m,h):
    return tuple(sorted(tuple(sorted((h*a%17,h*b%17))) for a,b in m))
def count():
    S=starters(17)
    assert len(S)==3857
    edges={e:1<<i for i,e in enumerate(combinations(range(1,17),2))}
    bits={m:sum(edges[e] for e in m) for m in S}
    total=0
    for h in range(1,17):
        fixed=[bits[m] for m in S if scale(m,h)==m]
        same=sum(not(a&b) for a,b in combinations(fixed,2))
        swapped=sum(bits[m]&bits[scale(m,h)]==0 and scale(m,h*h)==m for m in S)//2
        print(h,same,swapped)
        total+=same+swapped
    assert total%16==0
    print('orbits',total//16)
if __name__=='__main__':count()
