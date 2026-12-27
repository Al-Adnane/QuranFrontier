# Explicit certificate for the two stored Sha(E)[phi] generators: coverings G_u, Jacobian check, local points at every bad place.
load('code/step4_classes.sage')
import math
from localsol import ev, partial, val, point, dgrad
def hensel_data(F,res):
    """recompute valuations at the returned point and test the Hensel criterion in the chosen chart."""
    p=res["p"]; c=res["chart"]; a,b=res["a"],res["b"]
    P,da,db=dgrad(F,c,a,b,p)
    vF=val(ev(F,P),p); vg=min(val(da,p),val(db,p))
    return {"P":[int(x) for x in P],"v_F":None if vF>=10**9 else vF,"v_grad":vg,"hensel_ok":bool(vF>2*vg)}
def lift(F,res,prec=40):
    # for the smooth case return the high-precision point
    return res.get("point")
def real_point(Fd):
    # cubic in t for s=1,X=0 ... generic: find real root of F(0,1,t)
    import numpy as np
    coeffs=[Fd.get((0,0,3),0),Fd.get((0,1,2),0),Fd.get((0,2,1),0),Fd.get((0,3,0),0)]
    r=np.roots(coeffs); r=[x.real for x in r if abs(x.imag)<1e-9]
    return r
reps={"rep1":(0,2,0,0,0),"rep2":(1,0,2,0,0)}
EJ=EllipticCurve([124,0,239,0,0])
cert={}
for name,ex in reps.items():
    u,n=class_rep(ex); F=build_cubic_min(u,n); Fp=prim_int(F)
    Fd={tuple(m.exponents()[0]):int(c) for c,m in zip(Fp.coefficients(),Fp.monomials())}
    c4,c6=c4c6({k:Fr(v) for k,v in Fd.items()})
    D=disc({k:Fr(v) for k,v in Fd.items()})
    ratio4=Fr(c4)/Fr(int(EJ.c4())); ratio6=Fr(c6)/Fr(int(EJ.c6()))
    mu2=ratio6/ratio4
    import math
    mu_=Fr(math.isqrt(mu2.numerator),math.isqrt(mu2.denominator))
    print(name,"class vector",ex,"u'=",u,"n=",n)
    print("  cubic coefficients (X^3,X^2s,X^2t,Xs^2,Xst,Xt^2,s^3,s^2t,st^2,t^3):",[Fd.get(e,0) for e in [(3,0,0),(2,1,0),(2,0,1),(1,2,0),(1,1,1),(1,0,2),(0,3,0),(0,2,1),(0,1,2),(0,0,3)]])
    print("  c4,c6 =",c4,c6," ratio to E:",ratio4,ratio6," mu=",mu_," mu^4==ratio4:",mu_**int(4)==ratio4," mu^6==ratio6:",mu_**int(6)==ratio6)
    print("  discriminant =",D,"=",factor(abs(int(D))), " ;  Delta(E)=",EJ.discriminant(),"; Delta ratio mu^12:",Fr(int(D))/Fr(int(EJ.discriminant()))==mu_**int(12))
    primes=sorted(set([2,3,7,13,19,157,239])|set(q for q,_ in factor(abs(int(D)))))
    cert[name]={"class_vector":list(ex),"cubic":{str(k):v for k,v in Fd.items()},"c4":str(c4),"c6":str(c6),"mu":str(mu_),"disc":str(D),"disc_factor":str(factor(abs(int(D)))),"places":{}}
    for p in primes:
        r=search(Fd,p)
        d=dict(r)
        if r["status"]=="soluble":
            if "a" in r: d.update(hensel_data(Fd,r))
            P=r["point"]; d["point"]=[int(x) for x in P]
            d["check_F_at_point_valuation"]=None if ev(Fd,P)==0 else int(val(ev(Fd,P),p))
        print("  p =",p,": ",{k:v for k,v in d.items() if k in ("status","method","chart","point","v_F","v_grad","hensel_ok","check_F_at_point_valuation")})
        cert[name]["places"][str(p)]={k:(v if not hasattr(v,'is_integer') else int(v)) for k,v in d.items()}
    rr=real_point(Fd); print("  real place: F(0:1:t)=0 has real root t =",rr,"(a real cubic form in one variable always has a real zero)")
    cert[name]["real_roots_of_F(0,1,t)"]=[float(x) for x in rr]
json.dump(cert,open('out/step8_certificates.json','w'),indent=1,default=str)
