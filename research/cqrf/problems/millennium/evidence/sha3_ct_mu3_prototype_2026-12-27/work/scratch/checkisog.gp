x; y;
E = ellinit([124,0,239,0,0]);
r = ellisogeny(E, [0,0]);
Ep = ellinit(r[1]);
print("Ep disc factors: ", factor(Ep.disc));
print("E disc factors: ", factor(E.disc));
\\ Build M_E field of E[3]: cubic factor 3x^3+15376x^2+88908x+171363
cx = 3*x^3 + 15376*x^2 + 88908*x + 171363;
comp = polcompositum(cx, x^2+x+1);
pb = polredbest(subst(comp[1],x,z),1);
M = nfinit(pb[1]);
zM = nfroots(M, x^2+x+1)[1];
xQ = nfroots(M, cx)[1];
yQ = nfroots(M, y^2 + (124*xQ+239)*y - xQ^3)[1];
print("Q on E? ", yQ^2 + (124*xQ+239)*yQ - xQ^3 == 0);
\\ apply isogeny via ellisogenyapply? needs points with Mod coefficients; try
iso = r[2];
P = [xQ,yQ];
print("try ellisogenyapply: ");
trap(, print("ERR"), R = ellisogenyapply(iso, P); print("R = ", R));
if(type(R)=="t_VEC" && #R>=2, print("R on Ep? ", yQ; ); print("check Ep curve: ", R[2]^2 + (124*R[1]+239)*R[2] - R[1]^3 - (-148180*R[1]-456082983) == 0));
\\ Better: use rational map from r[2]: try x' = r[2][1]/r[2][3]
xprime = subst(r[2][1], x, xQ)/subst(r[2][3], x, xQ);
print("xprime = ", xprime);
print("xprime numeric val approx ", lift(xprime));
\\ check if xprime equals -15376/3
print("xprime == -15376/3 ? ", xprime - (-15376/3) == 0);
\\ solve y' from curve Ep
yp = nfroots(M, y^2 + (124*xprime+239)*y - xprime^3 + 148180*xprime + 456082983);
print("yp count ", #yp);
if(#yp>0, print("yp[1]^2 relation check ", yp[1]^2 +(124*xprime+239)*yp[1] - xprime^3 +148180*xprime+456082983 == 0));
\\ Is yprime in Q(zeta3)? check if it is invariant under some galois automorphism of order3? 
if(#yp>0, gal=nfgaloisconj(M); for(i=1,#gal, g=gal[i]; yg=nfgaloisapply(M,g,yp[1]); if(yg==yp[1], print("fixed by gal ",i))));
