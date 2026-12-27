"""Check: for the 81 models, for every prime p<80: F has a singular point over F_p-bar-rational-over-F_p... we test singular points over F_p AND F_{p^2},F_{p^3}
is expensive; a cubic singular at a geometric point has its singular point defined over F_p (unique singular point of an irreducible cubic) unless
reducible. We test F_p-rational singular points (grad=F=0) and compare with p | Delta(F)."""
import json
from fractions import Fraction as Fr
from family import *
models={tuple(e):m for e,m in json.load(open('../out/family_models.json'))}
def sing_mod_p(A,B,C,K,p):
    # F=A x^3+B y^3+C z^3-K xyz ; gradient 3A x^2-Kyz, 3B y^2-Kxz, 3C z^2-Kxy
    pts=[(1,y,z) for y in range(p) for z in range(p)]+[(0,1,z) for z in range(p)]+[(0,0,1)]
    for (x,y,z) in pts:
        if (A*x**3+B*y**3+C*z**3-K*x*y*z)%p==0 and (3*A*x*x-K*y*z)%p==0 and (3*B*y*y-K*x*z)%p==0 and (3*C*z*z-K*x*y)%p==0: return True
    return False
primes=[p for p in range(2,80) if all(p%q for q in range(2,p))]
mism=0;tot=0;sing_cnt=0
for e,(A,B,C,K) in models.items():
    if e[4]!=0: continue
    D=int(disc(cubic_dict(A,B,C,K)))
    for p in primes:
        s=sing_mod_p(A,B,C,K,p); dv=(D%p==0)
        tot+=1; sing_cnt+=s
        if s!=dv:
            mism+=1; print("MISMATCH",e,(A,B,C,K),p,"singular_Fp",s,"p|Delta",dv)
print("pairs (model,p) tested:",tot," with an F_p-rational singular point:",sing_cnt," mismatches (singular F_p-point  vs  p | Delta):",mism)
print("note: p | Delta without an F_p-rational singular point would be reported as MISMATCH; none means the two agree on all pairs tested")
