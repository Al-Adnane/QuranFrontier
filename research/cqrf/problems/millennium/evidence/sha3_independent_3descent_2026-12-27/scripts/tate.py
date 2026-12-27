"""Conversion of a Weierstrass model with a rational 3-torsion point to integral Tate form
y^2 + a1 x y + a3 y = x^3  (3-torsion point at (0,0)). Fractions only; no PARI.
Formulas: Silverman AEC Table III.1.2, change x = u^2 x' + r, y = u^3 y' + u^2 s x' + t."""
from fractions import Fraction as F
from math import gcd

def invariants(a):
    a1,a2,a3,a4,a6 = a
    b2=a1*a1+4*a2; b4=2*a4+a1*a3; b6=a3*a3+4*a6
    b8=a1*a1*a6+4*a2*a6-a1*a3*a4+a2*a3*a3-a4*a4
    return b2,b4,b6,b8, -b2*b2*b8-8*b4**3-27*b6*b6+9*b2*b4*b6

def change(a, u, r, s, t):
    a1,a2,a3,a4,a6 = [F(x) for x in a]; u=F(u)
    n1=(a1+2*s)/u
    n2=(a2-s*a1+3*r-s*s)/u**2
    n3=(a3+r*a1+2*t)/u**3
    n4=(a4-s*a3+2*r*a2-(t+r*s)*a1+3*r*r-2*s*t)/u**4
    n6=(a6+r*a4+r*r*a2+r**3-t*a3-t*t-r*t*a1)/u**6
    return [n1,n2,n3,n4,n6]

def on_curve(a,x,y):
    a1,a2,a3,a4,a6=a
    return y*y+a1*x*y+a3*y == x**3+a2*x*x+a4*x+a6

def vp(n,p):
    v=0
    while n%p==0: n//=p; v+=1
    return v

def small_primes(n):
    n=abs(n); out=[]; d=2
    while d*d<=n and d<10**6:
        if n%d==0:
            out.append(d)
            while n%d==0: n//=d
        d+=1
    if n>1: out.append(n)   # remaining cofactor; only used for denominators (small)
    return out

def to_tate(a, T):
    """Return (a1,a3) integers, and the scaling factor u such that Tate = change(a,u,..)."""
    a=[F(x) for x in a]; T=[F(T[0]),F(T[1])]
    assert on_curve(a,T[0],T[1])
    b=change(a,1,T[0],0,T[1])           # translate T to the origin
    assert b[4]==0 and on_curve(b,F(0),F(0))
    assert b[2]!=0, "T is 2-torsion"
    s=b[3]/b[2]                          # tangent y = s x at the origin
    c=change(b,1,0,s,0)
    assert c[3]==0 and c[4]==0 and c[1]==0, ("not a flex / not 3-torsion", c)
    assert invariants(c)[4]==invariants(a)[4]   # discriminant preserved (u=1)
    a1,a3=c[0],c[2]
    # clear denominators: multiply a1 by q, a3 by q^3 (u = 1/q)
    dens=[a1.denominator,a3.denominator]
    ps=set()
    for d in dens: ps.update(small_primes(d))
    q=1
    for p in ps:
        k=max(-(-vp(a1.denominator,p)//1), -(-vp(a3.denominator,p)//3))
        q*=p**k
    A1=a1*q; A3=a3*q**3
    assert A1.denominator==1 and A3.denominator==1
    A1=int(A1); A3=int(A3); scale=F(1,q)
    # reduce while some p | a1 and p^3 | a3
    changed=True
    while changed:
        changed=False
        for p in set(small_primes(A3))|{2,3,5,7}:
            while A3%(p**3)==0 and A1%p==0:
                A1//=p; A3//=p**3; scale*=p; changed=True
    d0=invariants([A1,0,A3,0,0])[4]
    return A1, A3, d0
