read("mu3_localtools.gp");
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
Trel = rnfisnorminit(polL1, y^3-181, 1);
rnf = rnfinit(L1, y^3-181);
toM(e) = subst(subst(lift(lift(e)), w, zM), y, th);
{lift_b(a)=
  my(r=rnfisnorm(Trel,a), xi=toM(r[1]), sxi, s2xi, x0);
  sxi=nfgaloisapply(M,gsig,xi); s2xi=nfgaloisapply(M,gsig,sxi);
  x0=sxi*s2xi^2;
  x0*nfgaloisapply(M,gtau,x0)
}
{toL2poly(e)=
  my(v1=nfalgtobasis(M,Mod(1,M.pol)), v2=nfalgtobasis(M,th), v3=nfalgtobasis(M,th^2), vv=nfalgtobasis(M,e));
  my(B=matconcat([v1,v2,v3]));
  my(c=matinverseimage(B, vv));
  if(c==0, error("not in L2"));
  c
}
{evalL2(e, thp)= my(c=toL2poly(e)); c[1] + c[2]*thp + c[3]*thp^2}
a1 = Mod(w, polL1); a2 = Mod(39*w+52, polL1);
b1 = lift_b(a1); b2 = lift_b(a2);
bp1 = 7*th^2+40*th+217; bp2 = 59*th^2+314*th+3011;
print("check b1 vs paper up to cube: ", #nfroots(M, x^3 - b1/bp1));
print("check b2/(9*bp2) cube: ", #nfroots(M, x^3 - b2/(9*bp2)));
\\ roots theta_p
N=24;
th2 = 5 + O(2^N); for(i=1,10, th2 = th2 - (th2^3-181)/(3*th2^2));
th3 = 34 + O(3^N); for(i=1,12, th3 = th3 - (th3^3-181)/(3*th3^2));
th13 = 1200 + O(13^N); for(i=1,10, th13 = th13 - (th13^3-181)/(3*th13^2));
print("theta roots check: ", th2^3-181, " ; ", th3^3-181, " ; ", th13^3-181);
\\ tangent at T in L2: xT,yT evaluated
{tangentT_at(xp, yp, thp)=
  my(xt=evalL2(xT,thp), yt=evalL2(yT,thp), m);
  m = (3*xt^2 - 96*xt - 1248)/(2*yt);
  yp - yt - m*(xp - xt)
}
\
\\ local matrix function: p, iw1, thp, points per row [x,y], bs list, a list
{localmat(p, iw1, thp, Np, pts, bs, aas)=
  my(LD=ct_localdatag(p,iw1), H=LD[5], deg=LD[6], inv=if(deg%3==1,1,2), n=#aas, m=#bs,
     amat=vector(n,j,ct_coordsg(aas[j],LD)), xi=vector(m,i,0), Tmat=matrix(n,m), expo, co, bq, tT, c);
  for(j=1,n, if(#amat[j]!=1, error("a class not unique"), amat[j]=amat[j][1]));
  for(i=1,m,
    bq=evalL2(bs[i],thp);
    tT=tangentT_at(pts[i][1], pts[i][2], thp);
    c=bq/tT;
    co=ct_classL1qp(c, 0, p, LD, Np);
    xi[i]=co;
    print("p=",p," row ",i," class(b/tanT)=",co);
    for(j=1,n, expo=0; for(r=1,#co, for(s=1,#co, expo += co[r]*H[r,s]*amat[j][s])); Tmat[i,j]=(inv*expo)%3);
  );
  [Tmat, LD[6], xi, amat]
}
N2=14;
P2r = [4 + O(2^N2), 68 + O(2^N2)];
print("a classes p2: ", ct_coordsg(a1,ct_localdatag(2,1)), ct_coordsg(a2,ct_localdatag(2,1)));
print("p=2 matrix (our b): ", localmat(2,1,th2,N2,[P2r,P2r],[b1,b2],[a1,a2])[1]);
print("p=2 matrix (paper b): ", localmat(2,1,th2,N2,[P2r,P2r],[bp1,bp2],[a1,a2])[1]);
N3=24;
x1p = 4 + O(3^N3); y1p = 23 + O(3^N3); for(i=1,14, y1p = y1p - (y1p^2 - (x1p^3-48*x1p^2-1248*x1p-8112))/(2*y1p));
x2p = 1/9 + O(3^N3); y2p = 271/27 + O(3^N3); for(i=1,14, y2p = y2p - (y2p^2 - (x2p^3-48*x2p^2-1248*x2p-8112))/(2*y2p));
pts3 = [[x1p,y1p],[x2p,y2p]];
print("p=3 matrix (our b): ", localmat(3,1,th3,N3,pts3,[b1,b2],[a1,a2])[1]);
print("p=3 matrix (paper b): ", localmat(3,1,th3,N3,pts3,[bp1,bp2],[a1,a2])[1]);
N13=14;
x13a = 6 + O(13^N13); y13a = 10 + 4*13 + 12*13^2 + O(13^N13);
x13b = 13 + O(13^N13); y13b = 4*13 + 3*13^2 + 5*13^3 + O(13^N13);
pts13 = [[x13a,y13a],[x13b,y13b]];
prs13 = idealprimedec(L1,13);
iw13=0; for(i=1,#prs13, if(nfmodpr(L1, Mod(w,polL1), nfmodprinit(L1,prs13[i]))==3, iw13=i));
print("iw13 = ", iw13);
print("p=13 matrix (our b): ", localmat(13,iw13,th13,N13,pts13,[b1,b2],[a1,a2])[1]);
print("p=13 matrix (paper b): ", localmat(13,iw13,th13,N13,pts13,[bp1,bp2],[a1,a2])[1]);
\\ p=181 check classes
prs181 = idealprimedec(L1,181);
print("primes over 181 roots: ", [nfmodpr(L1, Mod(w,polL1), nfmodprinit(L1,prs181[i])) | i<-vector(#prs181,k,k)]);
for(i=1,#prs181, print("181 prime ",i," a1 class ", ct_coordsg(a1,ct_localdatag(181,i)), " a2 class ", ct_coordsg(a2,ct_localdatag(181,i))));
