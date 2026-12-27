"""Local solubility of a plane cubic F (integer coefficients dict {(i,j,k):c}) over Q_p.
Method: points of P^2(Q_p) = chart c (coordinate c =1, earlier coordinates divisible by p, written p*a).
Hensel (multivariable, one free variable): if v(F(P)) > 2*min v(dF/da,dF/db) at an integer representative then a p-adic zero exists
within the class. Exhaustive tree over residues mod p^k: an empty frontier PROVES insolubility."""
import numpy as np
def ev(F,P):
    return sum(c*P[0]**i*P[1]**j*P[2]**k for (i,j,k),c in F.items())
def partial(F,P,idx):
    s=0
    for e,c in F.items():
        if e[idx]==0: continue
        t=c*e[idx]
        for m in range(3):
            ee=e[m]-(1 if m==idx else 0)
            if ee: t*=P[m]**ee
        s+=t
    return s
def val(n,p):
    if n==0: return 10**9
    v=0
    while n%p==0: n//=p; v+=1
    return v
def point(c,a,b,p):
    idx=[i for i in range(3) if i!=c]
    P=[0,0,0]; P[c]=1
    P[idx[0]]=(p if idx[0]<c else 1)*a
    P[idx[1]]=(p if idx[1]<c else 1)*b
    return P
def dgrad(F,c,a,b,p):
    P=point(c,a,b,p); idx=[i for i in range(3) if i!=c]
    da=partial(F,P,idx[0])*(p if idx[0]<c else 1)
    db=partial(F,P,idx[1])*(p if idx[1]<c else 1)
    return P,da,db
def hensel_lift(F,c,a,b,p,prec=40):
    """Newton lift of a smooth point to precision p^prec. returns projective integer vector P with v(F(P))>=prec."""
    mod=p**prec
    P,da,db=dgrad(F,c,a,b,p)
    var=0 if da%p else 1
    for _ in range(prec.bit_length()+3):
        P,da,db=dgrad(F,c,a,b,p)
        f=ev(F,P)
        d=da if var==0 else db
        inv=pow(d,-1,mod)
        step=(f*inv)%mod
        if var==0: a=(a-step)%mod
        else: b=(b-step)%mod
    P=point(c,a,b,p)
    return P,val(ev(F,P),p)
def search(F,p,nodecap=400000,maxdepth=60):
    """returns dict(status, ...)"""
    total=0
    sing=[]  # singular-residue nodes to expand
    Fc=[(e,c) for e,c in F.items()]
    ar=np.arange(p,dtype=object) if p>3000 else np.arange(p,dtype=np.int64)
    for c in range(3):
        idx=[i for i in range(3) if i!=c]
        A,B=np.meshgrid(np.arange(p,dtype=np.int64),np.arange(p,dtype=np.int64),indexing='ij')
        P=[None]*3; P[c]=np.ones_like(A)
        P[idx[0]]=(p if idx[0]<c else 1)*A; P[idx[1]]=(p if idx[1]<c else 1)*B
        Pm=[x%p for x in P]
        def pw(x,e):
            r=np.ones_like(x)
            for _ in range(e): r=(r*x)%p
            return r
        Fv=np.zeros_like(A)
        for e,cf in Fc:
            Fv=(Fv+(cf%p)*pw(Pm[0],e[0])*pw(Pm[1],e[1])%p*pw(Pm[2],e[2]))%p
        zero=(Fv==0)
        def part(idxv):
            g=np.zeros_like(A)
            for e,cf in Fc:
                if e[idxv]==0: continue
                t=np.full_like(A,(cf*e[idxv])%p)
                for m in range(3):
                    ee=e[m]-(1 if m==idxv else 0)
                    if ee: t=(t*pw(Pm[m],ee))%p
                g=(g+t)%p
            return g
        ga=(part(idx[0])*(p if idx[0]<c else 1))%p
        gb=(part(idx[1])*(p if idx[1]<c else 1))%p
        smooth=zero&((ga!=0)|(gb!=0))
        if smooth.any():
            a,b=map(int,np.argwhere(smooth)[0])
            Pt,v=hensel_lift(F,c,a,b,p)
            return {"status":"soluble","method":"smooth point mod p, Newton lift","chart":c,"a":a,"b":b,"point":Pt,"v_F_at_point":v,"p":p}
        for a,b in np.argwhere(zero&~smooth):
            sing.append((c,int(a),int(b),1))
    # expand singular-residue nodes (valuation Hensel)
    frontier=sing; depth=1; total=len(frontier)
    while frontier and depth<maxdepth:
        nxt=[]
        for (c,a,b,k) in frontier:
            P,da,db=dgrad(F,c,a,b,p)
            vF=val(ev(F,P),p); gm=min(val(da,p),val(db,p))
            if vF>=10**9:
                return {"status":"soluble","method":"exact zero at integer rep","chart":c,"a":a,"b":b,"point":P,"p":p}
            if gm<10**9 and vF>2*gm:
                return {"status":"soluble","method":"Hensel valuation criterion v(F)>2v(grad)","chart":c,"a":a,"b":b,"k":k,"point":P,"v_F":vF,"v_grad":gm,"p":p}
            if vF<k: continue
            pk=p**k
            for i in range(p):
                for j in range(p):
                    a2,b2=a+pk*i,b+pk*j
                    P2=point(c,a2,b2,p)
                    if ev(F,P2)%(pk*p)==0: nxt.append((c,a2,b2,k+1))
        total+=len(nxt)
        if total>nodecap: return {"status":"undetermined","reason":"node cap","depth":depth,"p":p}
        frontier=nxt; depth+=1
    if not frontier: return {"status":"insoluble","proof":"no residue class mod p^k contains a zero (exhaustive tree empty)","depth":depth,"p":p}
    return {"status":"undetermined","reason":"depth cap","p":p}
