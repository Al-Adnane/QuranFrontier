load('code/torsor_build.sage')
import sys, json, itertools; sys.path.insert(0,'code')
from cubic_invariants import *
from localsol import search
from fractions import Fraction as Fr
def todict(F): return {tuple(m.exponents()[0]):Fr(int(QQ(c).numerator()),int(QQ(c).denominator())) for c,m in zip(F.coefficients(),F.monomials())}
S_primes=[7,13,19,157]
# prime elements pi_p=a+b*zeta of norm p
def find_pi(p):
    for a in range(-40,41):
        for b in range(-40,41):
            if a*a-a*b+b*b==p and a>0 and b>=0: return (QQ(a),QQ(b))
PI={p:find_pi(p) for p in S_primes}
print("pi_p:",PI)
def kmul(p,q): a,b=p;c,d=q; return (a*c-b*d,a*d+b*c-b*d)
def kconj(p): a,b=p; return (a-b,-b)         # conj(zeta)=zeta^2=-1-zeta  -> a+b(-1-zeta)=(a-b)-b zeta
def kpow(p,e):
    r=(QQ(1),QQ(0))
    for _ in range(e): r=kmul(r,p)
    return r
ZETA=(QQ(0),QQ(1))
def class_rep(ex):
    """ex=(e0,e7,e13,e19,e157): u' = zeta^e0 * prod pi^e * conj(pi)^(2e) (integral, ==prod (pi/conj pi)^e mod cubes), n=prod p^e"""
    u=kpow(ZETA,ex[0]); n=QQ(1)
    for p,e in zip(S_primes,ex[1:]):
        if e:
            pi=PI[p]
            # e=1: pi*conj(pi)^2 ; e=2: pi^2*conj(pi)  (both == (pi/conj pi)^e mod cubes; norm p^3, so n gets p^1 only)
            u=kmul(u,kmul(kpow(pi,e),kpow(kconj(pi),3-e))); n*=p
    assert u[0]**2-u[0]*u[1]+u[1]**2==n^3
    return u,n
def prim_int(F):
    d=lcm([QQ(c).denominator() for c in F.coefficients()]); G=F*d
    g=gcd([ZZ(c) for c in G.coefficients()]); return G/g
def cube_class_equal(u1,u2):
    Ks.<s1>=QuadraticField(-3); zz=(-1+s1)/2
    e=lambda p: p[0]+p[1]*zz
    q=e(u1)/e(u2)
    return q.is_power_of(3) if hasattr(q,'is_power_of') else None
def is_cube_K(q):
    Ks=q.parent()
    R.<T>=Ks[]
    return len((T^3-q).roots())>0
Ks.<s1>=QuadraticField(-3); zz=(-1+s1)/2
E=lambda p: p[0]+p[1]*zz
stored=[("rep1",(QQ(-5)/7,QQ(3)/7),(1,1,0,0,0)),("rep2",(QQ(-8)/13,QQ(-15)/13),(2,0,1,0,0))]
allex=list(itertools.product(range(3),repeat=5))
match={}
for name,u,exs in stored:
    hits=[ex for ex in allex if is_cube_K(E(u)/E(class_rep(ex)[0]))]
    inv=[ex for ex in allex if is_cube_K(E(u)*E(class_rep(ex)[0]))]
    print(name,"u =",u,"matches class vector (mod cubes) =",hits,"; matches inverse class:",inv,"; stored exponent vector claim:",exs)
    match[name]=hits
json.dump({k:[list(h) for h in v] for k,v in match.items()},open('out/stored_class_match.json','w'))
