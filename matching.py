"""Arithmetic cross-checks for INVOLUTIONS.md. No search over colourings."""
from fractions import Fraction
from math import comb, prod

def identity(k):
    sign=(-1)**(k//2)
    mid=comb(k,k//2)
    factor=prod(Fraction(-s,k+1-s) for s in range(1,k,2))
    assert factor==Fraction(sign*mid,2**k)
    assert k*mid>2**k
    for m in range(1,k-1):
        f=2*k-2*m
        a=min(f-1,k-1)
        for b in (a,a-2):
            assert 0<b<=f and 0<=k-1-b<=2*m and (k-1-b)%2==0
    return sign,Fraction(2**k-sign*mid,k+1)

if __name__=='__main__':
    for k in range(4,202,2):identity(k)
    assert identity(16)==(1,3098)
    print('k=16: T=I+3098')
