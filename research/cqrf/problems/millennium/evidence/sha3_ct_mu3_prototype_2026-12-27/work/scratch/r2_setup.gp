E = ellinit([124,0,239,0,0]);
iso = ellisogeny(E, [0,0]);
Ep = ellinit(iso[1]);
A = iso[1]; \\ [a1,a2,a3,a4,a6]
print("B = E' = ", A);
comp = polcompositum(x^3-239, x^2+x+1);
pb = polredbest(subst(comp[1], x, z), 1);
pM = pb[1]; M = nfinit(pM);
print("M poly = ", pM);
print("M disc = ", M.disc, " factors ", factor(M.disc));
zM = nfroots(M, x^2+x+1)[1];
th = nfroots(M, x^3-239)[1];
print("checks zM: ", zM^2+zM+1==0, " th: ", th^3==239);
xT = 3*th^2 + 124*th; yT = 956;
xS = -15376/3; yS = (1908775 - 1900171*zM)/9;
print("S on B? ", yS^2 + (A[1]*xS+A[3])*yS - (xS^3+A[4]*xS+A[5]) == 0);
print("T on B? ", yT^2 + (A[1]*xT+A[3])*yT - (xT^3+A[4]*xT+A[5]) == 0);
BM = ellinit([A[1],A[2],A[3],A[4],A[5]], M);
S = [Mod(xS,M.pol), yS]; TT = [xT, Mod(yT,M.pol)];
print("3S=O? ", ellmul(BM,S,3)==[0], " 3T=O? ", ellmul(BM,TT,3)==[0]);
gal = nfgaloisconj(M);
gsig=0; gtau=0;
for(i=1,#gal, g=gal[i]; if(nfgaloisapply(M,g,zM)==zM && nfgaloisapply(M,g,TT)==elladd(BM,TT,S), gsig=g); if(nfgaloisapply(M,g,zM)==zM^2 && nfgaloisapply(M,g,TT)==TT && nfgaloisapply(M,g,S)==ellneg(BM,S), gtau=g));
print("found gsig ", gsig!=0, " gtau ", gtau!=0);
print("gsig: S fix ", nfgaloisapply(M,gsig,S)==S, " T->T+S ", nfgaloisapply(M,gsig,TT)==elladd(BM,TT,S));
print("gtau: T fix ", nfgaloisapply(M,gtau,TT)==TT, " S->-S ", nfgaloisapply(M,gtau,S)==ellneg(BM,S));
print("tau sigma vs sigma^2 tau: ", nfgaloisapply(M,gtau,nfgaloisapply(M,gsig,S))==nfgaloisapply(M,gsig,nfgaloisapply(M,gsig,nfgaloisapply(M,gtau,S))));
print("tau sigma(T) = ", nfgaloisapply(M,gtau,nfgaloisapply(M,gsig,TT)), " sigma^2 tau(T) = ", nfgaloisapply(M,gsig,nfgaloisapply(M,gsig,nfgaloisapply(M,gtau,TT))));
\\ L1 and classes
L1 = nfinit(w^2+w+1); polL1 = w^2+w+1;
pw7 = 1+3*w; pw13 = 1+4*w; pw19 = 2+5*w; pw157 = 1+13*w;
g7 = pw7/subst(pw7,w,w^2); g13 = pw13/subst(pw13,w,w^2); g19 = pw19/subst(pw19,w,w^2); g157 = pw157/subst(pw157,w,w^2);
\\ check rep1/rep2 classes
rep1 = Mod(-5/7+3/7*w, polL1); rep2 = Mod(-8/13-15/13*w, polL1);
print("rep1/(g7^2) cube L1? ", #nfroots(L1, x^3 - rep1/g7^2));
print("rep2/(w*g13*g157^2)?? check: ");
\\ basis elements in class coordinates:
e1 = w*g157^2; e2 = g7; e3 = g13*g157^2; e4 = g19*g157^2;
for(i=1,4, my(e=if(i==1,e1,if(i==2,e2,if(i==3,e3,e4)))); print("e",i," = ", e));
\\ convert to L1 elements Mod
e1m = Mod(lift(e1), polL1); e2m = Mod(lift(e2), polL1); e3m = Mod(lift(e3), polL1); e4m = Mod(lift(e4), polL1);
\\ compare rep2 with e1*e3^2 (exponent (1,0,2,0,0)): e1*e3^2 = w*g157^2 * g13^2*g157^4 = w*g13^2*g157^6 = w*g13^2 (g157^3 cube? g157 is ratio of conjugates with norm1; g157^3 maybe cube? class symmetric; let's check) -> class (1,0,2,0,0)
print("rep2/(e1*e3^2) cube L1? ", #nfroots(L1, x^3 - rep2/(e1m*e3m^2)));
print("e1 class vector check direct? use local prime later");
\\ lifts via rnfisnorm
Trel = rnfisnorminit(polL1, y^3-239, 1);
rnf = rnfinit(L1, y^3-239);
toM(e) = subst(subst(lift(lift(e)), w, zM), y, th);
{lift_b_r2(a)=
  my(r=rnfisnorm(Trel,a), xi, sxi, s2xi, x0);
  if(r[2]!=1, error("rnfisnorm obstruction ", r[2]));
  xi=toM(r[1]);
  if(rnfeltnorm(rnf, r[1])!=a, error("norm mismatch"));
  sxi=nfgaloisapply(M,gsig,xi); s2xi=nfgaloisapply(M,gsig,sxi);
  x0=sxi*s2xi^2;
  x0*nfgaloisapply(M,gtau,x0)
}
aList = [e1m,e2m,e3m,e4m];
for(i=1,4, print("lifting a",i); my(a=aList[i]); my(r=rnfisnorm(Trel,a)); print("  q=",r[2]," normok=",rnfeltnorm(rnf,r[1])==a); my(xi=toM(r[1])); my(sxi=nfgaloisapply(M,gsig,xi)); my(s2xi=nfgaloisapply(M,gsig,sxi)); my(x0=sxi*s2xi^2); my(b=x0*nfgaloisapply(M,gtau,x0)); print("  b in L2? ", nfgaloisapply(M,gtau,b)==b); my(xM=subst(lift(lift(a)),w,zM)); print("  tau(a)/a^2 cube M? ", #nfroots(M, x^3 - nfgaloisapply(M,gtau,xM)/xM^2)); print("  sigma(b)/(ab) cube M? ", #nfroots(M, x^3 - nfgaloisapply(M,gsig,b)/(xM*b))); print("  normM(Q) b factors: ", factor(norm(b)); ); );
