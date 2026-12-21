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
    group=np.array([g(range(16)) for g in Q.G4],dtype=np.uint8)
    x=np.ascontiguousarray(M,dtype=np.uint8)
    y=np.empty_like(x)
    s=np.empty(len(x),dtype=np.uint16)
    f(x.ctypes.data,group.ctypes.data,len(x),y.ctypes.data,s.ctypes.data)
    return y,s
def info(r,k):
    odd=sum(v for i,v in enumerate(r) if i.bit_count()%2)
    d=[sum(r[z] for z in range(16) if z&i and not z&j) for i,j in combinations([1,2,4,8],2)]
    dist=min(min(u,k-u) for u in d)
    if dist<2:
        if dist:return 0
        for (i,bit),delta in zip(combinations([1,2,4,8],2),d):
            if delta in (0,k):
                return Q.triple(tuple(r[j]+r[j+bit] for j in range(16) if not j&bit))
        raise AssertionError('missing duplicate')
    return (min(odd,2*k-odd),dist)
def generate(k):
    reps=Q.setup(k)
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
        count=Q.triple(t)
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
    with open(f'quad{k}.pkl','wb') as out:pickle.dump((meta,eqs),out)
if __name__=='__main__':
    for k in map(int,sys.argv[1:]):generate(k)
