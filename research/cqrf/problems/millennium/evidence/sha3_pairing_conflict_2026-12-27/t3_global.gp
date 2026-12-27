default(parisizemax,"2G");
E=ellinit([11,0,630,0,0]); S=[2,3,5,7,15679];
rk=ellrank(E); G=rk[4]; print("gens E: ",G," rank bounds ",rk[1],rk[2]);
print("ellsaturation at 3 (index bound): ",ellsaturation(E,G,3)," ; at 2: ",ellsaturation(E,G,2));
\\ also whole saturation up to 100
Gs=ellsaturation(E,G,100); print("saturated gens (bound 100): ",Gs);
\\ Kummer map P -> y-class vector in F3^5 (exponents of S-units mod cubes), via p-adic valuations; require y to be an S-unit
vecS(n)={my(v=vector(5)); \\ valuations mod 3; primes outside S must have valuation = 0 mod 3
  for(i=1,5, v[i]=valuation(n,S[i])%3);
  my(m=n); for(i=1,5, m=m/S[i]^valuation(n,S[i]));
  my(F=factor(abs(m))); for(k=1,#F~, if(F[k,2]%3, error("bad prime outside S with v!=0 mod 3: ",F[k,1])));
  v}
ycls(P)= if(P==[0], vector(5), if(P==[0,0], vecS(1/630), vecS(P[2])));
Tt=[0,0];
imgs=[ycls(Gs[1]),ycls(Gs[2]),ycls(Tt)]; print("y-class vectors (g1,g2,T): ",imgs);
M=Mat(imgs~); \\ rows
print("dim image of E(Q) under y-map = ",matrank(Mod(matrix(3,5,i,j,imgs[i][j]),3)));
\\ homomorphism sanity: y(P+Q)=y(P)y(Q), y(P+T)=y(P)y(T)
chk=[ycls(elladd(E,Gs[1],Gs[2]))-imgs[1]-imgs[2], ycls(elladd(E,Gs[1],Tt))-imgs[1]-imgs[3], ycls(elladd(E,Gs[2],Tt))-imgs[2]-imgs[3], ycls(ellmul(E,Gs[1],3)), ycls(elladd(E,Gs[1],ellneg(E,Gs[2])))-imgs[1]+imgs[2]];
print("hom checks mod 3 (all must be 0): ",apply(v->v%3,chk));
\\ Sel^phihat(E') inside Q(S,3)=F3^5 : condition at 15679: class must be trivial in Qp*/cubes
p=15679; cl(n)={my(v=valuation(n,p),u=n/p^v); [v%3, znlog(Mod(u,p),znprimroot(p))%3]};
gen=[2,3,5,7,15679];
A=matrix(2,5,i,j,cl(gen[j])[i]);
print("cond matrix at 15679 rows(val,unit) cols=2,3,5,7,15679: ",A);
K=matker(Mod(A,3)); print("dim Sel^phihat(E') = ",#K, "  basis cols: ",lift(K));
\\ is each of 7 and 5 in image?  rank test
Mim=matrix(3,5,i,j,imgs[i][j]);
r0=matrank(Mod(Mim,3));
for(t=1,2, c=[5,7][t]; vv=vecS(c); Mx=matconcat([Mim;vv]); print("class ",c," vec ",vv," rank with image ",matrank(Mod(Mx,3))," (image rank ",r0,")"));
Mx=matconcat([Mim;vecS(5);vecS(7)]); print("rank(image,5,7)=",matrank(Mod(Mx,3)));
quit;
