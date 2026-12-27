\\ Kummer image of E(Q) under y : E(Q)/phihat E'(Q) -> Q*/Q*^3, using saturated generators
default(parisizemax,"2G");
E=ellinit([11,0,630,0,0]);
g1=[-28,-98]; g2=[-105/4,-525/8]; T=[0,0];
print("on curve: ",ellisoncurve(E,g1)," ",ellisoncurve(E,g2)," ",ellisoncurve(E,T));
print("order T: ",ellorder(E,T));
\\ saturation
print("ellsaturation of [g1,g2] at primes up to 100: ",ellsaturation(E,[g1,g2],100));
print("heights: ",ellheight(E,g1)," ",ellheight(E,g2)," regulator via matrix: ",matdet(ellheightmatrix(E,[g1,g2])));
print("ellrank: ",ellrank(E));
\\ y-values mod cubes, exponents at 2,3,5,7,15679
pr=[2,3,5,7,15679];
vec(q)={my(f=factor(numerator(q)*denominator(q)^2),v=vector(5),e);
  for(i=1,#f~,if(f[i,1]<0,next); e=f[i,2]%3; if(e==0,next); my(k=0); for(j=1,5,if(pr[j]==f[i,1],k=j)); if(k==0,error("prime outside S with exponent not 0 mod 3: ",q)); v[k]=e); v};
P=[g1,g2,T,elladd(E,g1,g2),elladd(E,g1,ellneg(E,g2)),ellmul(E,g1,2),elladd(E,ellmul(E,g1,2),g2),elladd(E,g1,T)];
names=["g1","g2","T","g1+g2","g1-g2","2g1","2g1+g2","g1+T"];
for(i=1,#P,if(P[i]==T,print("T: y(T)=0 (zero of y): class of T is obtained below as y(g1+T)/y(g1)");next);print(names[i],"  y=",P[i][2],"  class vec (exps at 2,3,5,7,15679 mod 3): ",vec(P[i][2])));
\\ hom check y(P+Q)=y(P)y(Q)  mod cubes
for(i=1,2,for(j=1,2,my(S=elladd(E,P[i],P[j]));my(w=vec(S[2]));my(w2=(vec(P[i][2])+vec(P[j][2]))%3);print("y(P",i,"+P",j,") ",w,"  product ",w2,"  equal ",w==w2)));
print("class y(T) := y(g1+T)/y(g1) = ",(vec(P[8][2])-vec(P[1][2]))%3,"   (630 has class ",vec(630),")");
quit;
