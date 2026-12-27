B = ellinit([0,-48,0,-1248,-8112]);
comp = polcompositum(x^3-181, x^2+x+1);
pb = polredbest(subst(comp[1], x, z), 1);
pM = pb[1]; M = nfinit(pM);
zM = nfroots(M, x^2+x+1)[1]; th = nfroots(M, x^3-181)[1];
xT = 156/(th-4); yT = 156*th/(th-4); yS = 52*(1+2*zM);
BM = ellinit([0,-48,0,-1248,-8112], M);
S = [Mod(0,M.pol), yS]; TT = [xT, yT];
gal = nfgaloisconj(M);
gsig=0; gtau=0;
for(i=1,#gal, g=gal[i]; if(nfgaloisapply(M,g,zM)==zM && nfgaloisapply(M,g,TT)==elladd(BM,TT,S), gsig=g); if(nfgaloisapply(M,g,zM)==zM^2 && nfgaloisapply(M,g,TT)==TT, gtau=g));
print("gsig found ", gsig!=0, " gtau found ", gtau!=0);
L1 = nfinit(w^2+w+1); polL1 = w^2+w+1;
Trel = rnfisnorminit(polL1, y^3-181, 1);
rnf = rnfinit(L1, y^3-181);
L2 = nfinit(y^3-181);
toM(e) = subst(subst(lift(lift(e)), w, zM), y, th);
{process(a, bpaper, label)=
  my(r, xi, sxi, s2xi, x0, b, rat);
  r = rnfisnorm(Trel, a);
  print(label, ": q=", r[2], " relnorm check=", rnfeltnorm(rnf, r[1])==a);
  xi = toM(r[1]);
  sxi = nfgaloisapply(M, gsig, xi);
  s2xi = nfgaloisapply(M, gsig, sxi);
  x0 = sxi * s2xi^2;
  b = x0 * nfgaloisapply(M, gtau, x0);
  print(label, ": tau fixes b? ", nfgaloisapply(M, gtau, b)==b);
  rat = b/bpaper;
  print(label, ": b/bpaper cube in M? ", #nfroots(M, x^3 - rat)>0);
  \\ express b in L2=Q(theta): check b in L2 by expressing in th basis? b should be fixed by tau; verify by comparing with polynomial in th: subst(lift(b), z, ...)? skip
  print(label, ": |N_{M/Q}(b)| check via norm b = ", norm(b));
  print(label, ": b = ", b);
  print(label, ": ratio = ", rat);
};
a1 = Mod(w, polL1); a2 = Mod(39*w+52, polL1);
bp1 = 7*th^2+40*th+217;
bp2 = 59*th^2+314*th+3011;
process(a1, bp1, "a1");
process(a2, bp2, "a2");
\\ analyse a2 ratio
r2 = b>0; \\ dummy
