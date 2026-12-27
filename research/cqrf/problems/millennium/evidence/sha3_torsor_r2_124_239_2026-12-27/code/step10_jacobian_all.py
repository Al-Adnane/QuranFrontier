import json,sys,math
from fractions import Fraction as Fr
sys.path.insert(0,'code')
from cubic_invariants import *
c4E,c6E,DE=235710112,-3618822822616,25940980578149
order=[(3,0,0),(2,1,0),(2,0,1),(1,2,0),(1,1,1),(1,0,2),(0,3,0),(0,2,1),(0,1,2),(0,0,3)]
def factor(n):
    n=abs(n); f={}; d=2
    while d*d<=n and d<10**6:
        while n%d==0: f[d]=f.get(d,0)+1; n//=d
        d+=1
    if n>1: f[n]=f.get(n,0)+1
    return f
rows=json.load(open('out/all_243_cubics.json')); ok=0; allprimes=set(); out=[]
for r in rows:
    F={e:Fr(c) for e,c in zip(order,r['c']) if c}
    c4,c6=c4c6(F); r4=c4/c4E; r6=c6/c6E; m2=r6/r4
    mu=Fr(math.isqrt(m2.numerator),math.isqrt(m2.denominator))
    good= mu*mu==m2 and mu**4==r4 and mu**6==r6
    D=disc(F); assert D.denominator==1
    f=factor(int(D)); allprimes|=set(f)
    out.append({"class":r['class'],"mu":str(mu),"iso_to_E_over_Q":good,"disc_primes":sorted(f)})
    ok+=good
print("cubics checked:",len(rows),"; Jacobian isomorphic to E over Q (c4,c6 ratio = mu^4,mu^6, mu rational):",ok)
print("all primes dividing any discriminant:",sorted(allprimes))
json.dump(out,open('out/step10_jacobian_all.json','w'))
