"""Integral models of the cubics D_d : A X^3 + B Y^3 + C Z^3 = K XYZ, with (A,B,C,K) ~ (d,1,630/d,11) scaled.
Scaling freedom (exact): (A,B,C,K) -> (lam*A*al^3, lam*B*be^3, lam*C*ga^3, lam*K*al*be*ga). With al*be*ga=1 the
Jacobian is unchanged up to the overall factor lam (c4 -> lam^4 c4, c6 -> lam^6 c6, Delta -> lam^12 Delta).
Per prime p we choose (i,j,k), i+j+k=0, to minimise the content removed."""
from fractions import Fraction as Fr
from itertools import product
from math import gcd
from cubic_invariants import *
PR=[2,3,5,7,15679]
def vp(x,p):
    x=Fr(x)
    if x==0: return 10**9
    n,d=x.numerator,x.denominator; v=0
    while n%p==0: n//=p; v+=1
    while d%p==0: d//=p; v-=1
    return v
def class_value(e):   # e = exponent tuple for PR, returns rational d
    d=Fr(1)
    for p,k in zip(PR,e): d*=Fr(p)**k
    return d
def integral_model(e, k0=11, c0=630):
    d=class_value(e)
    A,B,C,K=d,Fr(1),Fr(c0)/d,Fr(k0)
    # per prime optimisation
    al=Fr(1);be=Fr(1);ga=Fr(1); lam=Fr(1)
    for p in PR+[]:
        v=[vp(A,p),vp(B,p),vp(C,p),vp(K,p)]
        best=None
        for i in range(-6,7):
            for j in range(-6,7):
                k=-i-j
                vals=[v[0]+3*i,v[1]+3*j,v[2]+3*k,v[3]]
                m=min(vals)
                if best is None or m>best[0]: best=(m,i,j,k)
        m,i,j,k=best
        al*=Fr(p)**i; be*=Fr(p)**j; ga*=Fr(p)**k; lam*=Fr(p)**(-m)
    A,B,C,K=lam*A*al**3,lam*B*be**3,lam*C*ga**3,lam*K*al*be*ga
    assert all(x.denominator==1 for x in (A,B,C,K)),(A,B,C,K)
    A,B,C,K=int(A),int(B),int(C),int(K)
    g=gcd(gcd(A,B),gcd(C,K))
    assert g==1,(g,)
    return (A,B,C,K)
def cubic_dict(A,B,C,K):
    return {(3,0,0):A,(0,3,0):B,(0,0,3):C,(1,1,1):-K}
