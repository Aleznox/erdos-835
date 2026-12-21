import quad as Q
from quadgen import canonical,info
from itertools import product
from math import comb,prod,factorial
from fractions import Fraction as F
from functools import lru_cache
Q.setup(16)
from verify4 import v,meta
vals={t:v[j] for j,(_,_,t) in meta.items()}
def count(t):
    if t not in vals:
        v=info(t,16)
        assert isinstance(v,int)
        vals[t]=v
    return vals[t]
def types(n,x,y):
    for z in product(*(range(max(0,a+b-c),min(a,b)+1) for c,a,b in zip(n,x,y))):
        yield tuple(c-a-b+r for c,a,b,r in zip(n,x,y,z))+tuple(a-r for a,r in zip(x,z))+tuple(b-r for b,r in zip(y,z))+z
def drop(t,bit):
    return tuple(t[i]+t[i+bit] for i in range(len(t)) if not i&bit)
def orbit(t):
    return factorial(32)//prod(map(factorial,t))
@lru_cache(None)
def prob(t):
    if len(t)==1:return F(1)
    if len(t)==2:return F(1,17)
    if len(t)==4:t=(t[0],0,t[2],0,0,t[1],0,t[3])
    return F(Q.triple(t),orbit(t))
def events(t,both):
    N=orbit(t)
    a=N*prob(drop(t,2))
    b=N*prob(drop(t,1))
    u=N*prob(drop(drop(t,2),1))
    return both,a-both,b-both,u-a-b+both
def moments(n,X):
    p=events(n,orbit(n)*prob(n))
    w=[]
    for x in X:
        t=tuple(a-b for a,b in zip(n,x))+x
        w.append(events(t,Q.triple(t)))
    return p,w
def inertia(A):
    a=[list(map(F,r)) for r in A]
    rank=0
    for i,r in enumerate(a):
        if r[i]<0 or (not r[i] and any(r)):return -1
        if r[i]:
            rank+=1
            for j in range(i+1,len(a)):
                u=a[j][i]/r[i]
                a[j]=[x-u*y for x,y in zip(a[j],r)]
    return rank

@lru_cache(None)
def coefficient(n,j,a,b,c,d):
    # common positive factors omitted
    def falling(x,i):
        return comb(x,i)*factorial(i)
    return sum((-1)**l*comb(j,l)*falling(a,j-l)*falling(d,j-l)*falling(b,l)*falling(c,l) for l in range(j+1))
def signed(n,J,X):
    A=[[[0]*len(X) for _ in X] for _ in range(4)]
    if not any(J):p,w=moments(n,X)
    for i,x in enumerate(X):
        for h,y in enumerate(X[:i+1]):
            ts=list(types(n,x,y))
            reps,_=canonical(ts)
            total=[0]*4
            for t,r in zip(ts,reps):
                factor=prod(coefficient(n[u],J[u],*t[u::4]) for u in range(4) if J[u])
                if factor:
                    for m,z in enumerate(events(t,count(r.tobytes()))):
                        total[m]+=factor*z
            for m,z in enumerate(total):
                if not any(J):
                    if not p[m]:assert not z and not w[i][m] and not w[h][m]
                    z=p[m]*z-w[i][m]*w[h][m]
                A[m][i][h]=A[m][h][i]=z
    return A
def test(d):
    n=(16-d,d,d,16-d)
    num=rank=size=dimension=0
    for J in product(*(range(v//2+1) for v in n)):
        h=[v-2*j for v,j in zip(n,J)]
        a,b,c,e=sorted(range(4),key=h.__getitem__)
        r=sum(h)//2-h[e]
        if r<0:continue
        dimension+=(min(r,h[a])+1)*prod(comb(u,j)-(comb(u,j-1) if j else 0) for u,j in zip(n,J))
        X=[]
        for i in range(min(r,h[a])+1):
            x=list(J)
            x[e]+=h[e]
            x[b]+=i
            x[c]+=r-i
            assert sum(x)==16 and all(u<=v-j for u,v,j in zip(x,n,J))
            X.append(tuple(x))
        for m,A in enumerate(signed(n,J,X)):
            q=inertia(A)
            assert q>=0,(d,J,m,A)
            rank+=q
            size+=len(A)
            num+=1
    assert dimension==comb(32,16)-comb(32,15)
    print(d,num,size,rank,flush=True)
for d in range(1,9):test(d)
# Pointwise binary table bounds for distinct complementary classes.
for t in Q.types(16):
    if all(2<=sum(t[z] for z in range(8) if z&i and not z&j)<=14
           for i,j in [(1,2),(1,4),(2,4)]):
        assert F(8,43095)<=prob(t)<=F(1,3315)
for _,_,t in meta.values():
    assert F(vals[t],orbit(t))<=F(1,36465)
print("All binary checks passed")
