# Explicit isomorphism E -> Q: U V W = 630 P^3, U+V+W = 11 P ; kappa(P) = V/U mod cubes versus y(P)
from sage.all import *
E=EllipticCurve([11,0,630,0,0])
R=PolynomialRing(QQ,'U,V,W'); U,V,W=R.gens()
Fq=U*V*W-630*((U+V+W)/11)**3
Fq=Fq*11**3
B1=(0,1,-1)
phi=EllipticCurve_from_cubic(Fq,B1,morphism=True)   # Q -> Weierstrass curve
W0=phi.codomain()
print("Weierstrass model of Q:",W0.ainvs(),"j=",W0.j_invariant(),"j(E)=",E.j_invariant(), "same j:",W0.j_invariant()==E.j_invariant())
iso=E.isomorphism_to(W0)
psi=phi.inverse()   # W0 -> Q  (map of curve)
gens=[E(-28,-98),E(QQ(-105)/4,QQ(-525)/8)]
T=E(0,0)
def kappa(P):
    # P in E ; go back to W0 then to Q
    Pw=iso(P) if P!=E(0) else W0(0)
    X=psi(Pw)   # point in P^2 (U:V:W)
    return X
import itertools
PR=[2,3,5,7,15679]
def vec(q):
    q=QQ(q); n=q.numerator()*q.denominator()**2
    v=[]
    for p in PR: v.append(ZZ(n).valuation(p)%3)
    m=ZZ(abs(n))
    for p in PR: m=m//(p**ZZ(abs(n)).valuation(p))
    assert m.is_prime_power() is False or True
    # leftover primes must have exponent multiple of 3
    for (p,e) in factor(m): assert e%3==0,(q,p,e)
    return v
def tup(a,b): return [(x-y)%3 for x,y in zip(a,b)]
ys={}
pts=[("g1",gens[0]),("g2",gens[1]),("g1+g2",gens[0]+gens[1]),("g1-g2",gens[0]-gens[1]),("2g1",2*gens[0]),("2g1+g2",2*gens[0]+gens[1]),("g1+T",gens[0]+T),("g2+T",gens[1]+T),("3g1+2g2",3*gens[0]+2*gens[1]),("g1+2g2",gens[0]+2*gens[1])]
yT=None
lams=[]
for nm,P in pts:
    X=kappa(P)
    kv=vec(X[1]/X[0]) if (X[0]!=0 and X[1]!=0) else None
    yv=vec(P[1])
    lam=tup(kv,yv) if kv else None
    print(nm,"(U:V:W)=",X,"kappa=[V/U]:",kv,"y:",yv,"kappa/y:",lam)
    if lam: lams.append(tuple(lam))
print("kappa/y constant over all tested points:",len(set(lams))==1,"; lambda class (exps at 2,3,5,7,15679) =",set(lams))
print("630 class:",vec(630)," 630^2 class:",[ (2*x)%3 for x in vec(630)])
X=kappa(T); print("psi(T)=",X)
