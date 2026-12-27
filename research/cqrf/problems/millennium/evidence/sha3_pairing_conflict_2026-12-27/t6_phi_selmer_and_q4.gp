default(parisizemax,"2G");
E=ellinit([11,0,630,0,0]);
\\ ---- (v) 3-division polynomial and Q4 cubic
dp=elldivpol(E,3); print("3-division polynomial = ",dp); fd=factor(dp); print("factorization over Q: ",fd);
c=3*x^3+121*x^2+20790*x+1190700; print("cubic == cofactor? ",dp==x*c, "  irreducible over Q? ",polisirreducible(c)," disc=",factor(poldisc(c)));
print("field of cubic: nfdisc factor=",factor(nfdisc(c))," Galois group (polgalois)=",polgalois(c));
print("elltors(E)=",elltors(E)," -> E(Q)[3]=Z/3 only");
\\ ---- (ii) S-unramified cyclic cubic characters and Selmer^phi
M=9*7*15679; G=znstar(M,1);
\\ generator characters: chi9 on (Z/9)*, chi7 on (Z/7)*, chi15679 on (Z/15679)*, as exponent of discrete log mod 3
chi(e,a)={ \\ e=[e1,e2,e3], a integer coprime to M; returns value in Z/3
  (e[1]*(znlog(Mod(a,9),Mod(2,9))%3) + e[2]*(znlog(Mod(a,7),Mod(3,7))%3) + e[3]*(znlog(Mod(a,15679),znprimroot(15679))%3))%3 }
\\ local conditions (phi-side image L_p, from t2_phi_local.out + Tamagawa sizes): trivial at 2,3,5,7 ; everything at 15679
\\ chi in Sel^phi iff chi_p == 0 in Hom(Qp*,Z/3) at p=2,3,5,7 (and unramified outside S: automatic)
loc_trivial(e,p)={ \\ chi local at p trivial?  ramified part nonzero -> not trivial; else need Frobenius p to be trivial
  if(p==3 && e[1]!=0, return(0)); if(p==7 && e[2]!=0, return(0));
  my(f=[if(p==3,0,e[1]), if(p==7,0,e[2]), e[3]]);  \\ remove the characters ramified AT p; those with e!=0 handled above
  my(a=p); \\ Frobenius at p acts through value of the prime-to-p part at p; p coprime to the other conductors
  my(v=0); if(p!=3, v+=e[1]*(znlog(Mod(p,9),Mod(2,9))%3)); if(p!=7, v+=e[2]*(znlog(Mod(p,7),Mod(3,7))%3)); v+=e[3]*(znlog(Mod(p,15679),znprimroot(15679))%3); (v%3)==0}
cnt=0; for(e1=0,2,for(e2=0,2,for(e3=0,2, ok=1; foreach([2,3,5,7],p, if(!loc_trivial([e1,e2,e3],p), ok=0)); if(ok, cnt++; print("  Sel^phi element e=",[e1,e2,e3])))));
print("|Sel^phi(E)| = ",cnt," => dim ",valuation(cnt,3));
print("cube residues mod 15679 of 2,3,5,7: ",[Mod(a,15679)^5226|a<-[2,3,5,7]]);
\\ ---- Greenberg-Wiles / Poitou-Tate dimension count
dimL=[0,0,0,0,0,2]; \\ v=inf,2,3,5,7,15679 : dim of phi-side local image
h0=[1,1,1,1,1,1];  \\ dim H0(Q_v,Z/3)
dimLperp=[0,1,2,1,2,0]; \\ phihat side local image dims (from t1_local.out)
dimH1=[0,1,2,1,2,2]; print("local duality dim L + dim L^perp = dim H1(Qv,Z/3): ",vector(6,i,dimL[i]+dimLperp[i]==dimH1[i]));
GW=1-0+sum(i=1,6,dimL[i]-h0[i]); print("GW: dim Sel^phi - dim Sel^phihat = h0(Z/3)-h0(mu3)+sum(dim L_v - h0(Qv,Z/3)) = ",GW);
\\ Tamagawa/Cassels version (p!=3): |E'/phiE|=|E(Qp)[phi]| c'_p/c_p ; |E/phihatE'|=|E'(Qp)[phihat]| c_p/c'_p
Ep=ellinit(ellisogeny(E,[0,0])[1]); Ep=ellminimalmodel(Ep);
foreach([2,5,7,15679],p, c1=elllocalred(E,p)[4]; c2=elllocalred(Ep,p)[4]; print("p=",p," c_p(E)=",c1," c_p(E')=",c2," |E'/phiE|=3*c'/c=",3*c2/c1,"  |E/phihatE'|=#mu3(Qp)*c/c'=",if(p%3==1,3,1)*c1/c2));
\\ ---- homomorphism/T-convention remark with RAW generators
S=[2,3,5,7,15679];
vecS(n)={my(v=vector(5)); for(i=1,5,v[i]=valuation(n,S[i])%3); v}
g1=vecS(-98); g2=vecS(-525/8); T1=vecS(630); Tm=vecS(1/630);
print("raw gens y-classes g1=",g1," g2=",g2," ; class(630)=",T1," class(1/630)=",Tm," ; g1-g2 mod 3 = ",vector(5,i,(g1[i]-g2[i])%3));
quit;
