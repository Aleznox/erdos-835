import quad as Q
import ctypes as C
from pathlib import Path
from math import comb,prod
from collections import Counter
import sys,pickle
import numpy as np
from itertools import combinations
def canonical(M):
    dll=C.CDLL(str(Path('reduce4.dll').resolve()))
    f=dll.reduce4
    f.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p]
    f.restype=None
    group=np.array([g(range(16)) for g in Q.G4 if g(range(16))[3]^g(range(16))[0] in (3,12)]*3,dtype=np.uint8)
    assert len(group)==384
    x=np.ascontiguousarray(M,dtype=np.uint8)
    y=np.empty_like(x)
    s=np.empty(len(x),dtype=np.uint16)
    f(x.ctypes.data,group.ctypes.data,len(x),y.ctypes.data,s.ctypes.data)
    return y,s//3
def distance(t,i,j):
    return sum(v for z,v in enumerate(t) if z&i and not z&j)
def aab(t,k,i=1,j=2):
    d=distance(t,i,j)
    p=Q.F(1+k*Q.F((-1)**d,comb(k,d)),(k+1)**2)
    n=Q.factorial(2*k)//prod(map(Q.factorial,t))
    x=2*(n*p-Q.triple(t))/k
    assert x.denominator==1 and x>=0
    return int(x)
def info(r,k):
    odd=sum(v for i,v in enumerate(r) if i.bit_count()%2)
    if any(distance(r,i,j) in (0,k) for i in [1,2] for j in [4,8]):return 0
    for i,j in [(1,2),(4,8)]:
        d=distance(r,i,j)
        if d in (1,k-1):return 0
        if d in (0,k):
            t=tuple(r[z]+r[z+j] for z in range(16) if not z&j)
            return aab(t,k,2,4) if j==2 else aab(t,k)
    return (min(odd,2*k-odd),2)
def generate(k):
    Q.setup(k)
    group=[g for g in Q.G3 if g(range(8))[4]^g(range(8))[0]==4]
    reps=sorted({min(g(t) for g in group) for t in Q.types(k)})
    eqs=set()
    meta={}
    vals={}
    for i,t in enumerate(reps):
        bottom=list(Q.choices(t,k))
        x=np.array(bottom,dtype=np.uint8)
        y,stab=canonical(np.column_stack((np.array(t)-x,x)))
        lookup={}
        for d,rep,s in zip(bottom,y,stab):
            key=rep.tobytes()
            if key not in vals:
                obj=info(key,k)
                if isinstance(obj,tuple):
                    v=len(meta)+1
                    meta[v]=(obj,int(s),key)
                    vals[key]=v
                else:vals[key]=-obj
            lookup[d]=vals[key]
        count=aab(t,k)
        for u in Q.choices(t,k-1):
            row=Counter()
            rhs=count*prod(comb(a,b) for a,b in zip(t,u))
            for j in range(8):
                if u[j]>=t[j]:continue
                v=lookup[u[:j]+(u[j]+1,)+u[j+1:]]
                if v<=0:rhs+=v*(u[j]+1)
                else:row[v]+=u[j]+1
            if row:eqs.add((tuple(sorted(row.items())),rhs))
            else:assert rhs==0
        if i%25==0:print(i,len(eqs),len(meta),flush=True)
    print(k,len(meta),len(eqs),Counter(a[0][0] for a in meta.values()),flush=True)
    with open(f'mixed{k}.pkl','wb') as out:pickle.dump((meta,eqs),out)
if __name__=='__main__':
    for k in map(int,sys.argv[1:]):generate(k)
