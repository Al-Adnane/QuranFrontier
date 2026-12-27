import itertools,sys
from fractions import Fraction as Fr
from family import *
Epc=(1511521,2765755439)
def factor_small(n):
    n=abs(n); out={}
    for p in [2,3,5,7,11,13,15679]:
        while n%p==0: out[p]=out.get(p,0)+1; n//=p
    if n!=1: out['rest']=n
    return out
rows=[]
for e in itertools.product(range(3),repeat=5):
    A,B,C,K=integral_model(e)
    F=cubic_dict(A,B,C,K)
    c4,c6=c4c6(F); D=disc(F)
    # Jacobian = E' ? c4/c4(E') = lam^4, c6/c6(E')=lam^6
    r4=Fr(c4)/Epc[0]; r6=Fr(c6)/Epc[1]; u2=r6/r4
    ok=(u2**2==r4) and r4>0 and (Fr(c4**3-c6**2,1728)==D)
    # lam: u2 = lam^2
    rows.append((e,(A,B,C,K),u2,ok,D))
bad=[r for r in rows if not r[3]]
print("classes:",len(rows)," Jacobian-isomorphic-to-E' (c4=lam^4 c4(E'), c6=lam^6 c6(E') with lam^2=c6 c4(E')/(c4 c6(E')) ) for all:",len(bad)==0)
mx=max(abs(max(r[1],key=abs)) for r in rows)
print("max |coefficient| over the 243 integral models:",mx)
import math
for e in [(0,0,0,0,0),(0,0,0,1,0),(0,0,1,0,0),(0,0,1,2,0),(0,0,2,1,0),(0,0,1,1,0),(0,0,2,2,0),(0,0,2,0,0),(0,0,0,2,0)]:
    r=[r for r in rows if r[0]==e][0]
    print("class",e,"(exps at 2,3,5,7,15679) model",r[1],"lam^2=",r[2],"Delta=",factor_small(int(r[4])) )
import json
json.dump([(r[0],r[1]) for r in rows],open("../out/family_models.json","w"))
