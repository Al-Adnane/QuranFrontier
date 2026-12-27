default(realprecision, 100);
E = ellinit([-7, 0, 7, 0, 0]);
Ep = ellinit([-7, 0, 7, 245, 2058]);

print("=== Local data at p=2,3,7,19 ===");
print("p=2:   E=", elllocalred(E, 2), "  E'=", elllocalred(Ep, 2));
print("p=3:   E=", elllocalred(E, 3), "  E'=", elllocalred(Ep, 3));
print("p=7:   E=", elllocalred(E, 7), "  E'=", elllocalred(Ep, 7));
print("p=19:  E=", elllocalred(E, 19), "  E'=", elllocalred(Ep, 19));

print("\n=== Global reduction (scaling factors) ===");
gE = ellglobalred(E);
gP = ellglobalred(Ep);
print("E:  N=", gE[1], " u=", gE[2][1]);
print("E': N=", gP[1], " u=", gP[2][1]);

print("\n=== 3-isogeny class ===");
print("ellisomat(E)[1] = ", ellisomat(E)[1]);

print("\n=== nfroots on Q(zeta_3) ===");
nf = nfinit(y^2+y+1);
print("nfroots x^3 - 1: ", #nfroots(nf, x^3-1));
print("nfroots x^3 - 2: ", #nfroots(nf, x^3-2));

print("\nDONE");
