import random, sys, subprocess
from fractions import Fraction as Fr
sys.path.insert(0,__file__.rsplit('/',1)[0])
from cubic_invariants import *
# 1. Hesse x^3+y^3+z^3+6m xyz: S=m-m^4, T=1-20m^3-8m^6 (Sturmfels)
for m in [Fr(0),Fr(1),Fr(3),Fr(-2,5),Fr(7,3)]:
    F={(3,0,0):1,(0,3,0):1,(0,0,3):1,(1,1,1):6*m}
    assert S_inv(F)==m-m**4 and T_inv(F)==1-20*m**3-8*m**6,m
print("Hesse values OK")
# 2. covariance: S(F∘M)=det^4 S(F), T(F∘M)=det^6 T(F), random cubics and matrices
random.seed(7)
mons=[(i,j,3-i-j) for i in range(4) for j in range(4-i)]
def det3(M):
    return (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1])-M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])+M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))
for _ in range(25):
    F={e:Fr(random.randint(-9,9),random.randint(1,4)) for e in mons}
    M=[[Fr(random.randint(-5,5),random.randint(1,3)) for _ in range(3)] for _ in range(3)]
    d=det3(M)
    if d==0: continue
    G=substitute(F,M)
    assert S_inv(G)==d**4*S_inv(F) and T_inv(G)==d**6*T_inv(F)
print("covariance S->det^4 S, T->det^6 T OK on 25 random cubics (exact)")
# 3. Jacobian check: cubic with a rational flex: Y^2Z + a1 XYZ + a3 YZ^2 = X^3 + a2 X^2Z + a4 XZ^2 + a6 Z^3 -> Jacobian is that curve
def weier_cubic(a1,a2,a3,a4,a6):
    return {(0,2,1):1,(1,1,1):a1,(0,1,2):a3,(3,0,0):-1,(2,0,1):-a2,(1,0,2):-a4,(0,0,3):-a6}
for a in [(0,0,0,-1,0),(1,0,1,4,-6),(124,0,239,0,0),(1,-1,0,-3,5),(0,1,1,-2,3)]:
    F=weier_cubic(*a); S,T=ST(F)
    a1,a2,a3,a4,a6=a
    b2=a1*a1+4*a2;b4=2*a4+a1*a3;b6=a3*a3+4*a6
    c4=b2*b2-24*b4; c6=-b2**3+36*b2*b4-216*b6
    # sign/orientation: F = -(curve) vs curve; S,T may flip sign of T under F->-F (det=-1 scalar: S->S,T->T for scalar -1? scalar -1 has det -1: S*1, T*1). report
    assert (-1296*S,5832*T)==(c4,c6),(a,S,T,c4,c6)
    print(a,"c4(F)=-1296*S, c6(F)=5832*T equals the Weierstrass c4,c6 of the curve: OK")
