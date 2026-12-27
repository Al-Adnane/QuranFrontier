"""Aronhold invariants S, T of a ternary cubic, exact rational arithmetic (fractions.Fraction).
Formulas: Sturmfels, Algorithms in Invariant Theory, 4.4 (ported by hand; tested in test_invariants.py).
Cubic given as dict {(i,j,k): coeff} for X^i Y^j Z^k, i+j+k=3.
NORMALISATION (established empirically in test_invariants.py on 5 curves with a rational flex): the Jacobian
has c4 = -1296*S, c6 = 5832*T (equal to c4,c6 of the Weierstrass cubic itself)."""
from fractions import Fraction as Fr
def coeffs(F):
    g=lambda e: Fr(F.get(e,0))
    a,b,c=g((3,0,0)),g((0,3,0)),g((0,0,3))
    a2,a3=g((2,1,0))/3,g((2,0,1))/3
    b1,b3=g((1,2,0))/3,g((0,2,1))/3
    c1,c2=g((1,0,2))/3,g((0,1,2))/3
    m=g((1,1,1))/6
    return a,b,c,a2,a3,b1,b3,c1,c2,m
def S_inv(F):
    a,b,c,a2,a3,b1,b3,c1,c2,m=coeffs(F)
    return (a*b*c*m-(b*c*a2*a3+c*a*b1*b3+a*b*c1*c2)
      - m*(a*b3*c2+b*c1*a3+c*a2*b1)
      + (a*b1*c2**2+a*c1*b3**2+b*a2*c1**2+b*c2*a3**2+c*b3*a2**2+c*a3*b1**2)
      - m**4+2*m**2*(b1*c1+c2*a2+a3*b3)
      - 3*m*(a2*b3*c1+a3*b1*c2)
      - (b1**2*c1**2+c2**2*a2**2+a3**2*b3**2)
      + (c2*a2*a3*b3+a3*b3*b1*c1+b1*c1*c2*a2))
def T_inv(F):
    a,b,c,a2,a3,b1,b3,c1,c2,m=coeffs(F)
    return (a**2*b**2*c**2-6*a*b*c*(a*b3*c2+b*c1*a3+c*a2*b1)
     - 20*a*b*c*m**3+12*a*b*c*m*(b1*c1+c2*a2+a3*b3)
     + 6*a*b*c*(a2*b3*c1+a3*b1*c2)
     + 4*(a**2*b*c2**3+a**2*c*b3**3+b**2*c*a3**3+b**2*a*c1**3+c**2*a*b1**3+c**2*b*a2**3)
     + 36*m**2*(b*c*a2*a3+c*a*b1*b3+a*b*c1*c2)
     - 24*m*(b*c*b1*a3**2+b*c*c1*a2**2+c*a*c2*b1**2+c*a*a2*b3**2+a*b*a3*c2**2+a*b*b3*c1**2)
     - 3*(a**2*b3**2*c2**2+b**2*c1**2*a3**2+c**2*a2**2*b1**2)
     + 18*(b*c*b1*c1*a2*a3+c*a*c2*a2*b3*b1+a*b*a3*b3*c1*c2)
     - 12*(b*c*c2*a3*a2**2+b*c*b3*a2*a3**2+c*a*c1*b3*b1**2+c*a*a3*b1*b3**2+a*b*a2*c1*c2**2+a*b*b1*c2*c1**2)
     - 12*m**3*(a*b3*c2+b*c1*a3+c*a2*b1)
     + 12*m**2*(a*b1*c2**2+a*c1*b3**2+b*a2*c1**2+b*c2*a3**2+c*b3*a2**2+c*a3*b1**2)
     - 60*m*(a*b1*b3*c1*c2+b*c1*c2*a2*a3+c*a2*a3*b1*b3)
     + 12*m*(a*a2*b3*c2**2+a*a3*c2*b3**2+b*b3*c1*a3**2+b*b1*a3*c1**2+c*c1*a2*b1**2+c*c2*b1*a2**2)
     + 6*(a*b3*c2+b*c1*a3+c*a2*b1)*(a2*b3*c1+a3*b1*c2)
     + 24*(a*b1*b3**2*c1**2+a*c1*c2**2*b1**2+b*c2*c1**2*a2**2+b*a2*a3**2*c2**2+c*a3*a2**2*b3**2+c*b3*b1**2*a3**2)
     - 12*(a*a2*b1*c2**3+a*a3*c1*b3**3+b*b3*c2*a3**3+b*b1*a2*c1**3+c*c1*a3*b1**3+c*c2*b3*a2**3)
     - 8*m**6+24*m**4*(b1*c1+c2*a2+a3*b3)-36*m**3*(a2*b3*c1+a3*b1*c2)
     - 12*m**2*(b1*c1*c2*a2+c2*a2*a3*b3+a3*b3*b1*c1)
     - 24*m**2*(b1**2*c1**2+c2**2*a2**2+a3**2*b3**2)
     + 36*m*(a2*b3*c1+a3*b1*c2)*(b1*c1+c2*a2+a3*b3)
     + 8*(b1**3*c1**3+c2**3*a2**3+a3**3*b3**3)
     - 27*(a2**2*b3**2*c1**2+a3**2*b1**2*c2**2)-6*b1*c1*c2*a2*a3*b3
     - 12*(b1**2*c1**2*c2*a2+b1**2*c1**2*a3*b3+c2**2*a2**2*a3*b3+c2**2*a2**2*b1*c1+a3**2*b3**2*b1*c1+a3**2*b3**2*c2*a2))
def ST(F): return S_inv(F),T_inv(F)
def c4c6(F): return -1296*S_inv(F),5832*T_inv(F)
def disc(F):
    c4,c6=c4c6(F); return (c4**3-c6**2)/Fr(1728)
def substitute(F,M):
    """F(M v): M 3x3 rational; returns dict. Exact polynomial expansion."""
    from collections import defaultdict
    # polynomials as dict exps->coef
    def mul(p,q):
        r=defaultdict(Fr)
        for e1,c1 in p.items():
            for e2,c2 in q.items():
                r[(e1[0]+e2[0],e1[1]+e2[1],e1[2]+e2[2])]+=c1*c2
        return r
    lin=[{(1,0,0):Fr(M[i][0]),(0,1,0):Fr(M[i][1]),(0,0,1):Fr(M[i][2])} for i in range(3)]
    out=defaultdict(Fr)
    for e,c in F.items():
        p={(0,0,0):Fr(1)}
        for i in range(3):
            for _ in range(e[i]): p=mul(p,lin[i])
        for k,v in p.items(): out[k]+=Fr(c)*v
    return {k:v for k,v in out.items() if v!=0}
