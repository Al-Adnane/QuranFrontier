a1,a3=124,239
M=matrix(QQ,[[1,0,0],[-124,-1,1],[0,-1,0]])   # from step1: v(P+T)=M v(P)
R3.<X,Y,Z>=QQ[]
F0=Y^2*Z-Y*Z^2+a1*X*Y*Z+a3*X^3
K2.<s0>=QuadraticField(-3)
zt=(-1+s0)/2
assert zt^2+zt+1==0
MK=M.change_ring(K2)
rows=[]
for lam in [K2(1),zt,zt^2]:
    ker=(MK.transpose()-lam).right_kernel(); assert ker.dimension()==1
    rows.append(ker.basis()[0])
print("eigenrows",rows)
# normalise: l1 rational (scale), l_zeta, l_zeta^2 = conj(l_zeta)
l1=rows[0]*(1/ rows[0][0]) if rows[0][0]!=0 else rows[0]
lz=rows[1]; lzb=vector(K2,[c.conjugate() for c in lz])
assert (lzb*MK==zt^2*lzb)
L=matrix(K2,[l1,lz,lzb])
print("L=",L, "det",L.det())
Li=L.inverse()
PR.<XX,WW,VV>=K2['XX,WW,VV'] if False else PolynomialRing(K2,['XX','WW','VV'])
vv=Li*vector(PR,[XX,WW,VV])
FK=PolynomialRing(K2,['X','Y','Z'])(F0)
Feig=F0.change_ring(K2)(*vv) if False else sum(c*prod(vv[i]^e for i,e in enumerate(m.exponents()[0])) for c,m in zip(F0.coefficients(),F0.monomials()))
print("F in eigencoordinates:",Feig)
print("monomials:",Feig.monomials())

# normalised Hesse constants used in torsor_build.sage
cX=Feig.coefficient({Feig.parent().gen(0):3}) if False else None
print("a =",Feig.monomial_coefficient(XX^3)," b =",Feig.monomial_coefficient(WW^3)," b' =",Feig.monomial_coefficient(VV^3)," d =",Feig.monomial_coefficient(XX*WW*VV))
print("torsor_build.sage constants: a=-1900171/27, b=-1906624/27, d=1906624/9 ; 124^3 =",124^3, "; 124^3-27*239 =",124^3-27*239)
