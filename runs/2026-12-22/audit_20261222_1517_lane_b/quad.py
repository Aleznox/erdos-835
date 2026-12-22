from three import types,det,F,comb,factorial,prod,lru_cache,defaultdict
from itertools import permutations
def gen(k):
    poly={(0,)*8:1}
    for _ in range(k//2):
        new=defaultdict(int)
        for t,x in poly.items():
            for u,y in det().items():
                new[tuple(a+b for a,b in zip(t,u))]+=x*y
        poly=new
    return poly
from operator import itemgetter


def transforms(d):
    return [itemgetter(*(sum(1<<p[j] for j in range(d) if i>>j&1)^f for i in range(1<<d))) for p in permutations(range(d)) for f in range(1<<d)]
G3=transforms(3)
G4=transforms(4)
@lru_cache(None)
def triple(t):
    n=factorial(2*k)//prod(map(factorial,t))
    K=[]
    for i,j in [(1,2),(1,4),(2,4)]:
        d=sum(t[r] for r in range(8) if r&i and not r&j)
        K.append(F((-1)**d,comb(k,d)))
    H=F(poly.get(t,0)*comb(2*k,k),n)
    val=n*(1+k*sum(K)+k*(k-1)*H)/(k+1)**3
    assert val.denominator==1
    return int(val)
def choices(t,s):
    if len(t)==1:
        if 0<=s<=t[0]:yield (s,)
    else:
        for i in range(max(0,s-sum(t[1:])),min(s,t[0])+1):
            for rest in choices(t[1:],s-i):yield (i,)+rest
def setup(size):
    global k,poly
    k=size
    triple.cache_clear()
    poly=gen(k)
    reps=sorted({min(g(t) for g in G3) for t in types(k)})
    print(k,'triples',len(reps),'positive',sum(bool(triple(t)) for t in reps),'stars',sum(sum(1 for _ in choices(t,k-1)) for t in reps),flush=True)
    return reps
if __name__=='__main__':
    for k in (6,10,12,16):setup(k)

