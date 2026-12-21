"""Check an exact rational three-block relaxation for problem 835."""
from collections import defaultdict
from functools import lru_cache
from fractions import Fraction as F
from math import comb,prod,factorial
from itertools import combinations
import sys

def det():
    pairs=[(i,7-i) for i in range(4)]
    def mon(*t):return tuple(t.count(i) for i in range(8))
    a={mon(*(p+p)):1 for p in pairs}
    a.update({mon(*(p+q)):-2 for p,q in combinations(pairs,2)})
    a[mon(0,3,5,6)]=a[mon(1,2,4,7)]=4
    return a
def types(k):
    for a in range(k+1):
        for b in range(k+1-a):
            for c in range(k+1-a-b):
                for d in range(k+1-a-max(b,c)):
                    e=k-a-b-c
                    f=k-a-b-d
                    g=k-a-c-d
                    h=2*k-a-b-c-d-e-f-g
                    if min(e,f,g,h)>=0:
                        yield (a,b,c,e,d,f,g,h)

def check(k):
    assert k>=2 and k%2==0
    q=k+1
    N=comb(2*k,k)
    terms=det()
    poly={(0,)*8:1}
    for _ in range(k//2):
        new=defaultdict(int)
        for t,x in poly.items():
            for u,y in terms.items():
                new[tuple(a+b for a,b in zip(t,u))]+=x*y
        poly=new
    @lru_cache(None)
    def prob(t):
        n=factorial(2*k)//prod(map(factorial,t))
        K=[]
        for i,j in [(1,2),(1,4),(2,4)]:
            d=sum(t[r] for r in range(8) if r&i and not r&j)
            K.append(F((-1)**d,comb(k,d)))
        H=F(poly.get(t,0)*N,n)
        mono=(1+k*sum(K)+k*(k-1)*H)/(q*q)
        two=[(1+k*v)/q-mono for v in K]
        diff=1-mono-sum(two)
        P=(mono/q,*(a/(q*k) for a in two),diff/(q*k*(k-1)))
        assert min(P)>=0
        assert all((n*p).denominator==1 for p in P)
        assert P[0]*q+sum(P[1:4])*q*k+P[4]*q*k*(k-1)==1
        for i,h in enumerate(K,1):
            same=P[0]+k*P[i]
            distinct=sum(P[1:4])-P[i]+(k-1)*P[4]
            assert same==(1+k*h)/(q*q) and distinct==(1-h)/(q*q)
            if h==1:assert distinct==0
            if h==F(-1,k):assert same==0
        return P
    stars=set()
    cells=set(types(k))
    assert len(cells)==sum(1 for _ in types(k))
    def weight(t):return factorial(2*k)//prod(map(factorial,t))
    assert sum(map(weight,cells))==N**3
    for t in cells:
        assert sum(t)==2*k and all(sum(t[r] for r in range(8) if r&i)==k for i in [1,2,4])
        p=prob(t)
        for flags,ix in [([2,1,4],[0,1,3,2,4]),([1,4,2],[0,2,1,3,4])]:
            u=tuple(t[sum(flags[i] for i in range(3) if r&(1<<i))] for r in range(8))
            assert u in cells and prob(u)==tuple(p[i] for i in ix)
        for flip in (1,2,4):
            u=tuple(t[r^flip] for r in range(8))
            assert u in cells and prob(u)==p,(t,u,p,prob(u))
        for b in range(4):
            if t[b+4]:
                v=list(t)
                v[b+4]-=1
                v[b]+=1
                stars.add(tuple(v))
    assert sum(map(weight,stars))==N*N*comb(2*k,k-1)
    for v in stars:
        assert sum(v)==2*k
        assert [sum(v[r] for r in range(8) if r&i) for i in [1,2,4]]==[k,k,k-1]
        total=[F(0)]*5
        for b in range(4):
            if not v[b]:continue
            u=list(v)
            u[b]-=1
            u[b+4]+=1
            assert tuple(u) in cells
            for i,p in enumerate(prob(tuple(u))):total[i]+=v[b]*p
        d=v[1]+v[5]
        h=F((-1)**d,comb(k,d))
        assert total==[(1+k*h)/(q*q)]*2+[(1-h)/(q*q)]*3
    print(k,len(cells),len(stars),'verified',flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    for k in map(int,sys.argv[1:] or [16]):check(k)
