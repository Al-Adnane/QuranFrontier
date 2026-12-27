\\ Example 4.1 (vBF): E: y^2 = x^3 - 48 x^2 - 1248 x - 8112, theta^3=181
B = ellinit([0,-48,0,-1248,-8112]);
print("disc B factors: ", factor(B.disc));
\\ Build M = Q(zeta3, theta), theta^3=181
comp = polcompositum(x^3-181, x^2+x+1);
pb = polredbest(subst(comp[1], x, z), 1);
pM = pb[1]; M = nfinit(pM);
print("M poly: ", pM);
print("M disc factors: ", factor(M.disc));
zM = nfroots(M, x^2+x+1)[1];
th = nfroots(M, x^3-181)[1];
print("zM^2+zM+1=0: ", zM^2+zM+1==0, " th^3=181: ", th^3==181);
\\ Points S=(0,52*sqrt(-3)), sqrt(-3)=1+2*zeta3
yS = 52*(1+2*zM);
xS = 0;
print("S on B? ", yS^2 - (xS^3 -48*xS^2 -1248*xS -8112) == 0);
\\ T
xT = 156/(th-4);
yT = 156*th/(th-4);
print("T on B? ", yT^2 - (xT^3 - 48*xT^2 - 1248*xT - 8112) == 0);
BM = ellinit([0,-48,0,-1248,-8112], M);
S = [Mod(xS,M.pol), yS]; TT = [xT, yT];
print("3S=O? ", ellmul(BM,S,3)==[0]);
print("3T=O? ", ellmul(BM,TT,3)==[0]);
print("T+S: ", elladd(BM,TT,S));
gal = nfgaloisconj(M);
for(i=1,#gal, g=gal[i]; zg=nfgaloisapply(M,g,zM); tg=nfgaloisapply(M,g,th); print("gal ",i," zfix=",zg==zM," th==th?",tg==th," Sfix=",nfgaloisapply(M,g,S)==S," Sneg=",nfgaloisapply(M,g,S)==ellneg(BM,S)," Tfix=",nfgaloisapply(M,g,TT)==TT," T+S=",nfgaloisapply(M,g,TT)==elladd(BM,TT,S)," T-S=",nfgaloisapply(M,g,TT)==ellsub(BM,TT,S)));
\\ Norm equation lift for a1=zeta3, a2=39 zeta3+52
L1 = nfinit(w^2+w+1);
polL1 = w^2+w+1;
a1 = Mod(w, polL1); a2 = Mod(39*w+52, polL1);
Trel = rnfisnorminit(polL1, y^3-181, 1);
rnf = rnfinit(L1, y^3-181);
\\ convert rnf element (Mod in y with coeff Mod in w) to M element
toM(e) = my(l = lift(e)); subst(subst(l, w, zM), y, th);
for(j=1,2, a = if(j==1,a1,a2); r = rnfisnorm(Trel, a); xiM = toM(r[1]);
  print("j=",j," q=",r[2]," Nrel check: ", rnfeltnorm(rnf, r[1])==a);
  sig_xi = nfgaloisapply(M, gal[3], xiM);
  sig2_xi = nfgaloisapply(M, gal[5], xiM);
  \\ b = N_{M/L2}(sigma(xi) sigma^2(xi)^2) = x * tau(x)
  x0 = sig_xi * sig2_xi^2;
  b = x0 * nfgaloisapply(M, gal[3], x0);
  print("  tau fixes b? ", nfgaloisapply(M, gal[3], b)==b);
  print("  b = ", b);
  \\ compare with paper b1=7 th^2+40 th+217, b2=59 th^2+314 th+3011
  bpaper = if(j==1, 7*th^2+40*th+217, 59*th^2+314*th+3011);
  ratio = b/bpaper;
  print("  ratio b/bpaper = ", ratio);
  print("  ratio is cube in M? ", #nfroots(M, x^3 - ratio)>0);
  print("  ratio is cube in L2? ", #nfroots(nfinit(y^3-181), x^3 - subst(lift(ratio), z, 0))); \\ wrong; skip
);
