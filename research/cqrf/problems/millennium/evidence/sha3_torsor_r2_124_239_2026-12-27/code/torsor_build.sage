# Q-rational plane cubic (3-covering of E representing a class of H^1(Q,E[phi]) = minus part of K*/K*^3, K=Q(zeta3))
# E: y^2+124xy+239y=x^3, T=(0,0). Derivation: RESULT.md.
# Hesse form of the embedded E over K (computed in step2_hesse.sage): a X^3 + b (W^3+V^3) + d X W V
a_h=QQ(-1900171)/27; b_h=QQ(-1906624)/27; d_h=QQ(1906624)/9
P3=PolynomialRing(QQ,['X','s','t'])
Xv,sv,tv=P3.gens()
def kmul(p,q):   # (a+b z)(c+d z), z^2=-1-z
    a,b=p; c,d=q
    return (a*c-b*d, a*d+b*c-b*d)
def kpow3(p):
    return kmul(kmul(p,p),p)
def build_cubic(u, n):
    """u=(A,B) means A+B*zeta (rational or polynomial entries allowed for A,B); N(u)=n^3, n rational.
    Returns F'(X,s,t)= a X^3 + b*Tr_{K/Q}(u*w^3) + d*n*X*N(w), w=s+t*zeta."""
    w=(sv,tv)
    w3=kpow3(w)
    uw3=kmul(u,w3)
    tr=2*uw3[0]-uw3[1]           # Tr(A+B z)=2A-B
    Nw=sv**2-sv*tv+tv**2
    return a_h*Xv**3 + b_h*tr + d_h*n*Xv*Nw
def norm(u): return u[0]**2-u[0]*u[1]+u[1]**2

def build_cubic_min(u, n):
    """Same covering, rescaled to a (near-)minimal model: X -> 124 X, divide by 124^3/27.
    G(X,s,t) = -(124^3-27*239) X^3 - Tr(u w^3) + 372*n*X*N(w).
    Jacobian invariants = those of E scaled by mu=9n (c4*mu^4, c6*mu^6): isomorphic to E over Q; model non-minimal only at 3 (and at primes of n)."""
    w=(sv,tv); uw3=kmul(u,kpow3(w)); tr=2*uw3[0]-uw3[1]
    Nw=sv**2-sv*tv+tv**2
    return -(124**3-27*239)*Xv**3 - tr + 372*n*Xv*Nw
