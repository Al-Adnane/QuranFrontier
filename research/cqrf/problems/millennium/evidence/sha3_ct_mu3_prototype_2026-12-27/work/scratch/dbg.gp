x; y;
M = nfinit(z^6 - 3*z^5 + 6*z^4 + 471*z^3 - 711*z^2 - 720*z + 57600);
zr = nfroots(M, x^2+x+1); zM = zr[1];
tr = nfroots(M, x^3-239); th = tr[1];
print("zM = ", zM);
print("th = ", th);
print("th^3 = ", th^3);
\\ try quadratic with rational coefficients
print("roots y^2-2: ", nfroots(M, y^2-2));
print("roots y^2-(zM): ", nfroots(M, y^2 - zM));
print("roots y^2 - y - 1: ", nfroots(M, y^2-y-1));
\\ the curve y for x=-15376/3
print("disc S = ", (124*(-15376/3)+239)^2 + 4*(-15376/3)^3);
fS = y^2 + (124*(-15376/3)+239)*y - (-15376/3)^3;
print("fS = ", fS);
print("roots fS: ", nfroots(M, fS));
print("nf roots via nfinit? ", nfroots(nfinit(fS*0+M.pol), fS));
