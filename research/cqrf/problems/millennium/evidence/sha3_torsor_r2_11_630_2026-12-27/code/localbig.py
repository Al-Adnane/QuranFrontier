"""Local solubility driver. Small p: exhaustive residue tree (localsol.search). Large p (15679): scan F_p for a SMOOTH zero mod p
(row-wise numpy), then Newton/Hensel-lift (localsol.hensel_lift)."""
import numpy as np
from localsol import *
def smooth_point_bigp(F,p,maxrows=None):
    Fc=list(F.items())
    Z=np.arange(p,dtype=np.int64)
    for y in range(p if maxrows is None else maxrows):
        # chart 0: X=1, Y=y, Z=z
        vals=np.zeros(p,dtype=np.int64)
        for (i,j,k),c in Fc:
            t=(c%p)*pow(y,j,p)%p
            vals=(vals+t*np.array([pow(1,0,p)]*1)[0]*pow_vec(Z,k,p))%p
        for z in np.nonzero(vals==0)[0]:
            z=int(z); P=[1,y,z]
            da=partial(F,P,1)%p; db=partial(F,P,2)%p
            if da or db:
                Pt,v=hensel_lift(F,0,y,z,p)
                return {"status":"soluble","method":"smooth point mod p (scan), Newton lift","chart":0,"a":y,"b":z,"point":Pt,"v_F_at_point":v,"p":p}
    return {"status":"no_smooth_point_in_chart0","p":p}
def pow_vec(Z,k,p):
    r=np.ones_like(Z)
    for _ in range(k): r=(r*Z)%p
    return r
def local_test(F,p):
    if p<2000: return search(F,p)
    return smooth_point_bigp(F,p)
def verify_point(F,r):
    """independent re-check of a reported p-adic point: valuations of F and of the gradient from scratch"""
    p=r["p"]; P=r["point"]; vF=val(ev(F,P),p)
    g=min(val(partial(F,P,i),p) for i in range(3))
    return vF,g
