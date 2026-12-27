x; y;
E = ellinit([124,0,239,0,0]);
r = ellisogeny(E, [0,0]);
Ep = ellinit(r[1]);
cx = 3*x^3 + 15376*x^2 + 88908*x + 171363;
comp = polcompositum(cx, x^2+x+1);
pb = polredbest(subst(comp[1],x,z),1);
M = nfinit(pb[1]);
xQ = nfroots(M, cx)[1];
yQ = nfroots(M, y^2 + (124*xQ+239)*y - xQ^3)[1];
P = [xQ,yQ];
print("P on E? ", ellisoncurve(E,P));
R = ellisogenyapply(r[2], P);
print("R = ", R);
print("R on Ep? ", ellisoncurve(Ep,R));
print("R[1] - (-15376/3) == 0? ", R[1] + 15376/3 == 0);
\\ express R[1] and R[2] in terms of z; check if they lie in L1=Q(zeta3)
zM = nfroots(M, x^2+x+1)[1];
print("R[1] in Q(zeta3)? deg? ");
\\ minimal polynomial of R[1]
print("minpoly R[1] = ", minpoly(R[1]));
print("minpoly R[2] = ", minpoly(R[2]));
