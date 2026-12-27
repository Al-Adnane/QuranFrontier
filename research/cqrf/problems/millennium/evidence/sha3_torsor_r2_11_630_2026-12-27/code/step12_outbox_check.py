"""Check the OUTBOX certificate torsor_certificate_r2_11_630.md: 7X^3 + Y^3 + 90Z^3 - 11XYZ = 0, points [0:0:1] mod 2,3,5 and [0:1:1] mod 7."""
from fractions import Fraction as Fr
from cubic_invariants import *
F={(3,0,0):7,(0,3,0):1,(0,0,3):90,(1,1,1):-11}
c4,c6=c4c6({k:Fr(v) for k,v in F.items()})
print("Aronhold c4,c6 of the OUTBOX cubic:",c4,c6,"; E' minimal c4,c6 = 1511521 2765755439 ; match:",(c4,c6)==(1511521,2765755439))
print("E  c4,c6 = -151679 -57314881 ; match with E:",(c4,c6)==(-151679,-57314881))
def ev(P): x,y,z=P; return 7*x**3+y**3+90*z**3-11*x*y*z
def grad(P):
    x,y,z=P; return (21*x*x-11*y*z, 3*y*y-11*x*z, 270*z*z-11*x*y)
for p,P in [(2,(0,0,1)),(3,(0,0,1)),(5,(0,0,1)),(7,(0,1,1))]:
    print("p=%d point %s: F(P)=%d, F(P) mod p=%d (is a zero mod p: %s); gradient mod p=%s -> %s"%(p,P,ev(P),ev(P)%p,ev(P)%p==0,[g%p for g in grad(P)],
          "SMOOTH point mod p, Hensel applies" if any(g%p for g in grad(P)) else "SINGULAR point mod p: Hensel does not apply, the table proves nothing at this p"))
print("p=15679: the certificate says 'not fully checked (heuristic)'. Now (this folder, step5): smooth point (1:211681...:272)  with v(F)>=40, v(grad)=0.")
