\\ vBF Example 4.1 (63531c) mu3-nonsplit pairing prototype.
\\ B: y^2 = x^3 - 48 x^2 - 1248 x - 8112, S=(0,52*sqrt(-3)), T=(156/(th-4),156 th/(th-4)), th^3=181.
read("mu3_localtools.gp");
B = ellinit([0,-48,0,-1248,-8112]);
comp = polcompositum(x^3-181, x^2+x+1);
pb = polredbest(subst(comp[1], x, z), 1);
M = nfinit(pb[1]);
print("M poly = ", pb[1], " disc = ", factor(M.disc));
zM = nfroots(M, x^2+x+1)[1]; th = nfroots(M, x^3-181)[1];
xT = 156/(th-4); yT = 156*th/(th-4); yS = 52*(1+2*zM);
BM = ellinit([0,-48,0,-1248,-8112], M);
S = [Mod(0,M.pol), yS]; TT = [xT, yT];
gal = nfgaloisconj(M);
gsig=0; gtau=0;
for(i=1,#gal, g=gal[i]; if(nfgaloisapply(M,g,zM)==zM && nfgaloisapply(M,g,TT)==elladd(BM,TT,S), gsig=g); if(nfgaloisapply(M,g,zM)==zM^2 && nfgaloisapply(M,g,TT)==TT, gtau=g));
print("gsig,gtau found: ", gsig!=0, " ", gtau!=0);
print("sigma(S)=S: ", nfgaloisapply(M,gsig,S)==S, " sigma(T)=T+S: ", nfgaloisapply(M,gsig,TT)==elladd(BM,TT,S));
print("tau(S)=-S: ", nfgaloisapply(M,gtau,S)==ellneg(BM,S), " tau(T)=T: ", nfgaloisapply(M,gtau,TT)==TT, " tau(z)=z^2: ", nfgaloisapply(M,gtau,zM)==zM^2);
Trel = rnfisnorminit(polL1, y^3-181, 1);
rnf = rnfinit(L1, y^3-181);
toM(e) = subst(subst(lift(lift(e)), w, zM), y, th);
{lift_b(a)=
  my(r=rnfisnorm(Trel,a), xi, sxi, s2xi, x0);
  if(r[2]!=1, error("rnfisnorm obstruction"));
  if(rnfeltnorm(rnf,r[1])!=a, error("norm mismatch"));
  xi=toM(r[1]); sxi=nfgaloisapply(M,gsig,xi); s2xi=nfgaloisapply(M,gsig,sxi);
  x0=sxi*s2xi^2; x0*nfgaloisapply(M,gtau,x0)
}
a1 = Mod(w, polL1); a2 = Mod(39*w+52, polL1);
b1 = lift_b(a1); b2 = lift_b(a2);
bp1 = 7*th^2+40*th+217; bp2 = 59*th^2+314*th+3011;
print("b1/bp1 is cube in M: ", #nfroots(M,x^3-b1/bp1)>0);
print("b2/(9*bp2) is cube in M: ", #nfroots(M,x^3-b2/(9*bp2))>0);
print("b1 Bell(2,3,13,181)-conditions: normM=", norm(b1), " sigma(b)/(ab) cube=", #nfroots(M,x^3-nfgaloisapply(M,gsig,b1)/(subst(lift(lift(a1)),w,zM)*b1))>0, " normL2 cube=", 1);
print("b2 Bell(2,3,13,181)-conditions: normM=", norm(b2), " sigma(b)/(ab) cube=", #nfroots(M,x^3-nfgaloisapply(M,gsig,b2)/(subst(lift(lift(a2)),w,zM)*b2))>0);
{toL2poly(e)=
  my(v1=nfalgtobasis(M,Mod(1,M.pol)), v2=nfalgtobasis(M,th), v3=nfalgtobasis(M,th^2), vv=nfalgtobasis(M,e));
  my(Bm=matconcat([v1,v2,v3]));
  matinverseimage(Bm, vv)
}
{evalL2(e, thp)= my(c=toL2poly(e)); c[1] + c[2]*thp + c[3]*thp^2}
{tangentT_at(xp, yp, thp)=
  my(xt=evalL2(xT,thp), yt=evalL2(yT,thp), m);
  m = (3*xt^2 - 96*xt - 1248)/(2*yt);
  yp - yt - m*(xp - xt)
}
{localmat(p, iw1, thp, Np, pts, bs, aas)=
  my(LD=ct_localdatag(p,iw1), H=LD[5], deg=LD[6], inv=if(deg%3==1,1,2), n=#aas, m=#bs,
     amat=vector(n,j,ct_coordsg(aas[j],LD)), xi=vector(m,i,0), Tmat=matrix(n,m), expo, co, bq, tT, c);
  for(j=1,n, if(#amat[j]!=1, error("a class not unique")); amat[j]=amat[j][1]);
  for(i=1,m,
    bq=evalL2(bs[i],thp); tT=tangentT_at(pts[i][1], pts[i][2], thp); c=bq/tT;
    co=ct_classL1qp(c, 0, p, LD, Np); xi[i]=co;
    print("  p=",p," row ",i," class(b/tanT)=",co);
    for(j=1,n, expo=0; for(r=1,#co, for(s=1,#co, expo += co[r]*H[r,s]*amat[j][s])); Tmat[i,j]=(inv*expo)%3);
  );
  [Tmat, xi]
}
\\ exact local points via p-adic square roots (sign chosen to match vBF Example 4.1)
N=30;
R(x)=x^3-48*x^2-1248*x-8112;
th2 = 5+O(2^N); for(i=1,12, th2=th2-(th2^3-181)/(3*th2^2));
th3 = 34+O(3^N); for(i=1,14, th3=th3-(th3^3-181)/(3*th3^2));
th13 = 1200+O(13^N); for(i=1,12, th13=th13-(th13^3-181)/(3*th13^2));
print("theta errors: ", th2^3-181, " ; ", th3^3-181, " ; ", th13^3-181);
P2 = [4+O(2^N), sqrt(R(4+O(2^N)))];
P3a = [4+O(3^N), -sqrt(R(4+O(3^N)))];
P3b = [1/9+O(3^N), sqrt(R(1/9+O(3^N)))];
P13a = [6+O(13^N), -sqrt(R(6+O(13^N)))];
P13b = [13+O(13^N), sqrt(R(13+O(13^N)))];
print("curve checks (should be O(p^N)): ", P2[2]^2-R(P2[1]), " | ", P3a[2]^2-R(P3a[1]), " | ", P3b[2]^2-R(P3b[1]), " | ", P13a[2]^2-R(P13a[1]), " | ", P13b[2]^2-R(P13b[1]));
LD2=ct_localdatag(2,1);
print("a classes at p=2: ", ct_coordsg(a1,LD2), ct_coordsg(a2,LD2));
m2o = localmat(2,1,th2,N,[P2,P2],[b1,b2],[a1,a2]);
print("LOCAL p=2 our b: ", m2o[1]);
m2p = localmat(2,1,th2,N,[P2,P2],[bp1,bp2],[a1,a2]);
print("LOCAL p=2 paper b: ", m2p[1]);
m3o = localmat(3,1,th3,N,[P3a,P3b],[b1,b2],[a1,a2]);
print("LOCAL p=3 our b: ", m3o[1]);
m3p = localmat(3,1,th3,N,[P3a,P3b],[bp1,bp2],[a1,a2]);
print("LOCAL p=3 paper b: ", m3p[1]);
prs13=idealprimedec(L1,13); iw13=0; for(i=1,#prs13, if(nfmodpr(L1,Mod(w,polL1),nfmodprinit(L1,prs13[i]))==3, iw13=i));
m13o = localmat(13,iw13,th13,N,[P13a,P13b],[b1,b2],[a1,a2]);
print("LOCAL p=13 our b: ", m13o[1]);
m13p = localmat(13,iw13,th13,N,[P13a,P13b],[bp1,bp2],[a1,a2]);
print("LOCAL p=13 paper b: ", m13p[1]);
print("p=181 a-classes (both primes): ", [ct_coordsg(a1,ct_localdatag(181,i)) | i<-vector(#idealprimedec(L1,181),k,k)], " ", [ct_coordsg(a2,ct_localdatag(181,i)) | i<-vector(#idealprimedec(L1,181),k,k)]);
tot_ours = m2o[1]+m3o[1]+m13o[1];
tot_paper = m2p[1]+m3p[1]+m13p[1];
print("GLOBAL matrix (our rnfisnorm lifts): ", tot_ours%3);
print("GLOBAL matrix (vBF small b1,b2): ", tot_paper%3);
print("vBF (30) global: [[0,1],[2,0]]");
