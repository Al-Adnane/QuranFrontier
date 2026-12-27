B = ellinit([0,-48,0,-1248,-8112]);
comp = polcompositum(x^3-181, x^2+x+1);
pb = polredbest(subst(comp[1], x, z), 1);
M = nfinit(pb[1]);
zM = nfroots(M, x^2+x+1)[1]; th = nfroots(M, x^3-181)[1];
xT = 156/(th-4); yT = 156*th/(th-4); yS = 52*(1+2*zM);
BM = ellinit([0,-48,0,-1248,-8112], M);
S = [Mod(0,M.pol), yS]; TT = [xT, yT];
gal = nfgaloisconj(M);
gsig=0; gtau=0;
for(i=1,#gal, g=gal[i]; if(nfgaloisapply(M,g,zM)==zM && nfgaloisapply(M,g,TT)==elladd(BM,TT,S), gsig=g); if(nfgaloisapply(M,g,zM)==zM^2 && nfgaloisapply(M,g,TT)==TT, gtau=g));
L1 = nfinit(w^2+w+1); polL1 = w^2+w+1;
Trel = rnfisnorminit(polL1, y^3-181, 1);
rnf = rnfinit(L1, y^3-181);
toM(e) = subst(subst(lift(lift(e)), w, zM), y, th);
aM(e) = subst(lift(lift(e)), w, zM);
iscubeL1(e) = #nfroots(L1, x^3 - e)>0;
iscubeM(e) = #nfroots(M, x^3 - e)>0;
iscubeQ(q) = my(n=abs(numerator(q)), d=abs(denominator(q))); my(sn=round(n^(1/3)), sd=round(d^(1/3))); if(sn^3==n && sd^3==d, 1, 0);
{process(a, label)=
  my(r, xi, xM, sxi, s2xi, x0, b, ta, c1, c3, nm);
  r = rnfisnorm(Trel, a);
  xi = toM(r[1]);
  sxi = nfgaloisapply(M, gsig, xi); s2xi = nfgaloisapply(M, gsig, sxi);
  x0 = sxi * s2xi^2; b = x0 * nfgaloisapply(M, gtau, x0);
  xM = aM(a);
  ta = nfgaloisapply(M, gsig, xM); \\ this is sigma not tau; need tau on L1 -> use gtau
  ta = nfgaloisapply(M, gtau, xM);
  c1 = iscubeM(ta / xM^2);
  nm = norm(b); \\ Norm M/Q(b)
  print(label, ": relnorm=", rnfeltnorm(rnf, r[1])==a, " tau(a)/a^2 cube M? ", c1, " NormM(Q)(b) factors=", factor(nm), " rational cube? ", iscubeQ(nm));
  c3 = iscubeM(nfgaloisapply(M, gsig, b)/(xM*b));
  print(label, ": sigma(b)/(a b) cube M? ", c3);
  print(label, ": sigma(b)/(a b) = ", nfgaloisapply(M, gsig, b)/(xM*b));
};
a1 = Mod(w, polL1); a2 = Mod(39*w+52, polL1);
process(a1, "a1");
process(a2, "a2");
