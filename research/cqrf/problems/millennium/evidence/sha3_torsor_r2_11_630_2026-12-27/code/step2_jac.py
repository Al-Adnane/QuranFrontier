"""Jacobian of a X^3+b Y^3+c Z^3 - 11 XYZ (abc=630) via Aronhold invariants, compared with E and E' (exact)."""
from fractions import Fraction as Fr
from cubic_invariants import *
Ec=(-151679,-57314881); Epc=(1511521,2765755439)   # from step1.out (PARI)
def cub(a,b,c,k=11): return {(3,0,0):Fr(a),(0,3,0):Fr(b),(0,0,3):Fr(c),(1,1,1):Fr(-k)}
def ratio(x,y): return Fr(x)/Fr(y)
for (a,b,c) in [(1,1,630),(7,1,90),(5,1,126),(1,7,90),(1,5,126),(35,1,18),(Fr(1,7),1,4410),(49,1,Fr(630,49))]:
    c4,c6=c4c6(cub(a,b,c))
    r4=ratio(c4,Epc[0]); r6=ratio(c6,Epc[1])
    # u^4=r4,u^6=r6 => u^2=r6/r4
    u2=r6/r4
    print((a,b,c),"c4(F)=",c4,"c6(F)=",c6,"| c4/c4(E')=",r4,"c6/c6(E')=",r6,"| u^2=",u2,"u^4==r4:",u2**2==r4,"| c4/c4(E)=",ratio(c4,Ec[0]))
    d=disc(cub(a,b,c)); print("   Delta(F)=",d)
