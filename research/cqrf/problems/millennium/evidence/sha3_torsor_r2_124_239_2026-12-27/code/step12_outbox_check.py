"""Check the OUTBOX equation  -5/7 X^3 + 3/7 Y^3 + 7 Z^3 - 124 XYZ = 0  (torsor_certificate_r2_124_239.md)."""
import sys,math
from fractions import Fraction as Fr
sys.path.insert(0,'code')
from cubic_invariants import *
from localsol import search, ev
c4E,c6E,DE=235710112,-3618822822616,25940980578149
# multiply by 7 for integrality (same curve): -5 X^3 + 3 Y^3 + 49 Z^3 - 868 XYZ
F={(3,0,0):-5,(0,3,0):3,(0,0,3):49,(1,1,1):-868}
c4,c6=c4c6({k:Fr(v) for k,v in F.items()}); D=disc({k:Fr(v) for k,v in F.items()})
print("cubic (x7):",F)
print("c4,c6 =",c4,c6,"  E:",c4E,c6E)
r4,r6=c4/c4E,c6/c6E; print("ratios:",r4,r6,"  (a Q-isomorphic Jacobian needs r4=mu^4, r6=mu^6, mu in Q)")
m2=r6/r4
print("mu^2 = r6/r4 =",m2, " perfect square in Q:", math.isqrt(m2.numerator)**2==m2.numerator and math.isqrt(m2.denominator)**2==m2.denominator if m2>0 else False)
print("j(cubic) = 1728*c4^3/(c4^3-c6^2) =",Fr(1728)*c4**3/(c4**3-c6**2)," j(E)=",Fr(1728)*c4E**3/(c4E**3-c6E**2))
print("same j-invariant as E:", Fr(1728)*c4**3/(c4**3-c6**2)==Fr(1728)*c4E**3/(c4E**3-c6E**2))
print("disc =",D)
print("claimed 'point mod p' [0:0:1]: F(0,0,1) =",ev(F,[0,0,1]),": zero mod 2:",ev(F,[0,0,1])%2==0," mod 3:",ev(F,[0,0,1])%3==0," mod 5:",ev(F,[0,0,1])%5==0," mod 7:",ev(F,[0,0,1])%7==0)
print("claimed [0:1:1] at 7: F(0,1,1) =",ev(F,[0,1,1]),"mod 7 =",ev(F,[0,1,1])%7)
for p in [2,3,5,7,13,19,157,239]:
    r=search(F,p,nodecap=10**6)
    print("local solubility of the OUTBOX cubic (x7) at p =",p,":",r["status"])
