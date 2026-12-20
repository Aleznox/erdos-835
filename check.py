"""Necessary prime-order types for Erdos 835, k=16. Python 3."""
from math import comb

def types():
    for q in range(2,33):
        if any(q%d==0 for d in range(2,q)):
            continue
        for m in range(1,32//q+1):
            f=32-m*q
            T=set(range(17,-1,-q))
            for i in range(m+1):
                for n in (15,17):
                    a=n-i*q
                    if 0<=a<=f:
                        T &= {a if n==17 else f-a}
            if not T:
                continue
            print("cliques",q,f,sorted(T))
            if q>17:
                continue  # consecutive windows
            if q in (11,13):
                a=16-q
                assert f==2*a and T=={a+1} and a%2==1
                continue  # impossible matching on a+2 points
            if q==2 and f==0:
                assert comb(18,2)//17==9
                T={t for t in T if t<=9}
            for t in sorted(T):
                yield q,f,t

if __name__=="__main__":
    rows=sorted(types())
    print("survivors",rows)
    assert rows==[(2,0,t) for t in range(1,10,2)]+[(2,2,1),(3,2,2),(5,2,2),(7,4,3),(17,15,0)]
    for q,f,t in rows:
        if q>2:
            assert (17+(q*q-1)*t)%(q*q)
            assert q*(17-t)>17
    assert 64*3*5*7==6720 and 17*16==272
