# Step 1: embed E: y^2+124xy+239y=x^3 as the plane cubic via L(O+T+2T) = <1, y/x, (y+a1x+a3)/x>,
# compute translation-by-T action M, eigen-coordinates over K=Q(zeta3), Hesse form.
a1,a3=124,239
E=EllipticCurve([a1,0,a3,0,0])
T=E(0,0); assert T.order()==3
print("disc",E.discriminant(), factor(E.discriminant()), "N", E.conductor(), factor(E.conductor()))
print("c4,c6",E.c4(),E.c6(), "j",E.j_invariant())
def vec(P):
    x,y=P.xy()
    return vector(QQ,[1,y/x,(y+a1*x+a3)/x])
# generic points: multiples of the two generators (+ T shifts); avoid points with x=0
G=[E(-478,57121),E(2868,57121)]
for g in G: assert g in E
pts=[]
for i in range(-3,4):
  for j in range(-3,4):
    P=i*G[0]+j*G[1]
    if P!=E(0) and P[0]!=0 and (P+T)!=E(0) and (P+T)[0]!=0: pts.append(P)
import random
random.seed(int(1))
random.shuffle(pts)
A=matrix([vec(P) for P in pts[:10]]); B=matrix([vec(P+T) for P in pts[:10]])
# B = A * M^t  (row vectors)  => v(P+T)^T = M v(P)^T
Mt=A.solve_right(B)
M=Mt.transpose()
print("M=",M)
# check on all remaining
ok=all(M*vec(P)==vec(P+T) for P in pts)
print("M verified on",len(pts),"points:",ok, " M^3=I:",M^3==1)
R.<X,Y,Z>=QQ[]
# coordinates (c0,c1,c2)=(1,y/x,w/x)=(X,Y,Z): Z-hom of u1^2u2-u1u2^2+a1u1u2+a3=0
Fc=Y^2*Z-Y*Z^2+a1*X*Y*Z+a3*X^3
print("embedded cubic",Fc)
print("on cubic:",all(Fc(*vec(P))==0 for P in pts))
print("invariance F(Mv)=F(v):", Fc(*(M*vector([X,Y,Z])))==Fc)
print("charpoly M",M.charpoly())
