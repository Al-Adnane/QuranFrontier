# Test: for integral cubic F, Delta(F)=(c4^3-c6^2)/1728 is an integer, and p | Delta  <=>  F mod p singular over closure(F_p).
import sys; sys.path.insert(0,'code')
from cubic_invariants import *
from fractions import Fraction as Fr
import random
random.seed(int(5))
R.<X,Y,Z>=ZZ[]
mons=[(i,j,3-i-j) for i in range(4) for j in range(4-i)]
bad=0; n=0; sing_cnt=0
for trial in range(300):
    F={e:random.randint(-6,6) for e in mons}
    # sometimes force singular mod p: make F divisible structure e.g. multiply some by p
    Fd={e:Fr(c) for e,c in F.items() if c}
    if not Fd: continue
    D=disc(Fd)
    assert D.denominator==1, ("non-integral disc",F)
    D=int(D)
    poly=sum(c*X^e[0]*Y^e[1]*Z^e[2] for e,c in F.items())
    for p in [2,3,5,7]:
        Fp=poly.change_ring(GF(p))
        Pr=ProjectiveSpace(2,GF(p),'x,y,z')
        x,y,z=Pr.coordinate_ring().gens()
        f=Fp(x,y,z)
        I=[f,f.derivative(x),f.derivative(y),f.derivative(z)]
        if all(g==0 for g in I): singular=True
        else:
            singular = Pr.subscheme([g for g in I if g!=0]).dimension()>=0
        n+=1; sing_cnt+=singular
        if singular != (D%p==0): bad+=1; print("MISMATCH",F,p,D,singular)
print("tests",n,"singular cases",sing_cnt,"mismatches",bad)
