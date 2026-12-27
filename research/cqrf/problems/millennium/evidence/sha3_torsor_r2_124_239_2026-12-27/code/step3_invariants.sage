load('code/torsor_build.sage')
import sys; sys.path.insert(0,'code')
from cubic_invariants import *
from fractions import Fraction as Fr
def todict(F):
    return {tuple(m.exponents()[0]):Fr(int(QQ(c).numerator()),int(QQ(c).denominator())) for c,m in zip(F.coefficients(),F.monomials())}
E=EllipticCurve([124,0,239,0,0]); c4E,c6E=int(E.c4()),int(E.c6())
R3.<X,Y,Z>=QQ[]
F0=todict(Y^2*Z-Y*Z^2+124*X*Y*Z+239*X^3)
c4,c6=c4c6(F0); print("embedded F0: c4,c6 =",c4,c6," E:",c4E,c6E, "ratio c4:",Fr(c4)/c4E,"ratio c6:",Fr(c6)/c6E)
def mu_ratio(F):
    c4,c6=c4c6(F)
    r4=Fr(c4)/c4E; r6=Fr(c6)/c6E
    # need rational mu with mu^4=r4, mu^6=r6 -> mu^2=r6/r4
    m2=r6/r4
    import math
    def isq(f):
        n,d=f.numerator,f.denominator
        if n<0: return None
        a,b=math.isqrt(n),math.isqrt(d)
        return Fr(a,b) if a*a==n and b*b==d else None
    mu=isq(m2)
    ok=mu is not None and mu**int(4)==r4 and mu**int(6)==r6
    return r4,r6,mu,ok
print("F0 (embedding):",mu_ratio(F0))
# trivial class u=1,n=1 and several classes
tests=[((QQ(1),QQ(0)),QQ(1)),((QQ(-5)/7,QQ(3)/7),QQ(1)),((QQ(-8)/13,QQ(-15)/13),QQ(1))]
for u,n in tests:
    uu=u; F=build_cubic(uu,n); print("u=",u,"N(u)=",norm(uu))
    Fd=todict(F); r=mu_ratio(Fd); print("  c4/c4E=",r[0]," c6/c6E=",r[1]," mu=",r[2]," iso over Q:",r[3])

print("--- rescaled (near-minimal) model build_cubic_min ---")
for u,n in tests:
    F=build_cubic_min(u,n); r=mu_ratio(todict(F)); print("u=",u,"n=",n," c4/c4E=",r[0]," c6/c6E=",r[1]," mu=",r[2])
    assert r[2]==Fr(int(9))*Fr(int(QQ(n).numerator()),int(QQ(n).denominator())), (r[2],n)
    # also confirm it equals the build_cubic model up to a scalar+diagonal change: both have same j
