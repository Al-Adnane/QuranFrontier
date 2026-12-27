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
a1 = Mod(w, polL1); a2 = Mod(39*w+52, polL1);
\\ lifts
r1 = rnfisnorm(Trel,a1); xi1=toM(r1[1]); sx1=nfgaloisapply(M,gsig,xi1); s2x1=nfgaloisapply(M,gsig,sx1); x01=sx1*s2x1^2; b1=x01*nfgaloisapply(M,gtau,x01);
r2 = rnfisnorm(Trel,a2); xi2=toM(r2[1]); sx2=nfgaloisapply(M,gsig,xi2); s2x2=nfgaloisapply(M,gsig,sx2); x02=sx2*s2x2^2; b2=x02*nfgaloisapply(M,gtau,x02);
\\ to L2 polynomial coordinates
{toL2poly(e)=
  my(v1=nfalgtobasis(M,Mod(1,M.pol)), v2=nfalgtobasis(M,th), v3=nfalgtobasis(M,th^2), vv=nfalgtobasis(M,e));
  my(B=matconcat([v1,v2,v3]));
  my(c=matinverseimage(B, vv));
  if(c==0, error("not in L2"));
  c
}
print("L2 coords of th: ", toL2poly(th));
print("L2 coords of xT: ", toL2poly(xT));
c1 = toL2poly(b1); c2 = toL2poly(b2);
print("b1 L2 coords: ", c1);
print("b2 L2 coords: ", c2);
\\ theta3 in Q3
N3 = 30;
th3 = 34 + O(3^N3);
for(i=1,12, th3 = th3 - (th3^3-181)/(3*th3^2));
print("th3^3-181 = ", th3^3-181);
b1q = c1[1] + c1[2]*th3 + c1[3]*th3^2;
b2q = c2[1] + c2[2]*th3 + c2[3]*th3^2;
print("b1q val ", valuation(b1q), " b2q val ", valuation(b2q));
\\ tangent at T in L2 coordinates: yT + mT(x-xT), mT = (3xT^2+2a2 xT + a4)/(2yT), a2=-48,a4=-1248
mT = (3*xT^2 + 2*(-48)*xT - 1248)/(2*yT);
print("mT L2 coords: ", toL2poly(mT));
print("yT L2 coords: ", toL2poly(yT));
\\ P1,P2 at p=3 lifted earlier
{lift_y(x, y0, p, N)= my(R = x^3 - 48*x^2 - 1248*x - 8112, y = y0 + O(p^N)); for(i=1,14, y = y - (y^2 - R)/(2*y)); y}
N=24;
xP1 = 4 + O(3^N); yP1 = lift_y(xP1, 23, 3, N);
xP2 = 1/9 + O(3^N); yP2 = lift_y(xP2, 271/27, 3, N);
\\ tan_T(P) = y - yT - mT*(x-xT), evaluate with theta=th3
yTq = toL2poly(yT)[1] + toL2poly(yT)[2]*th3 + toL2poly(yT)[3]*th3^2;
mTq = toL2poly(mT)[1] + toL2poly(mT)[2]*th3 + toL2poly(mT)[3]*th3^2;
xTq = toL2poly(xT)[1] + toL2poly(xT)[2]*th3 + toL2poly(xT)[3]*th3^2;
tT1 = yP1 - yTq - mTq*(xP1 - xTq);
tT2 = yP2 - yTq - mTq*(xP2 - xTq);
print("tT1 val ", valuation(tT1), " tT2 val ", valuation(tT2));
\\ paper tan_T formula check numeric
print("tT1 / paper formula difference: ", tT1 - (yP1 - 2*(th3+2)*xP1 + 156*(th3+4)/(th3-4)));
cP1 = b1q/tT1; cP2 = b2q/tT2;
print("b1/tanT(P1) = ", cP1); print("val ", valuation(cP1));
print("b2/tanT(P2) = ", cP2); print("val ", valuation(cP2));
LD3 = ct_localdatag(3);
print("class b1/tanT P1: ", ct_classL1qp(cP1, 0, 3, LD3, N-2));
print("class b2/tanT P2: ", ct_classL1qp(cP2, 0, 3, LD3, N-2));
