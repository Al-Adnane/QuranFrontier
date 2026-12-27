fE = 3*x^3 + 15376*x^2 + 88908*x + 171363;
fEp = x^3 - 266724*x - 457225403;
print("fE polredabs: ", polredabs(fE));
print("fEp polredabs: ", polredabs(fEp));
nE = nfinit(polredabs(fE));
nEp = nfinit(polredabs(fEp));
print("disc fE: ", nfdisc(fE), " factors ", factor(nfdisc(fE)));
print("disc fEp: ", nfdisc(fEp), " factors ", factor(nfdisc(fEp)));
print("disc fE field: ", nE.disc);
print("disc fEp field: ", nEp.disc);
print("nfsubfields fE: ", nfsubfields(fE));
print("nfsubfields fEp: ", nfsubfields(fEp));
\\ Check pure cubic radicand via polredabs forms x^3 - n
print("polredabs(fE,1): ", polredabs(fE,1));
print("polredabs(fEp,1): ", polredabs(fEp,1));
\\ compositum of each cubic with x^2+x+1
cE = polcompositum(fE, x^2+x+1);
cEp = polcompositum(fEp, x^2+x+1);
print("compositum E: ", cE[1]);
print("compositum Ep: ", cEp[1]);
print("deg cE: ", poldegree(cE[1]), " deg cEp: ", poldegree(cEp[1]));
mE = nfinit(polredbest(cE[1]));
mEp = nfinit(polredbest(cEp[1]));
print("M_E disc: ", mE.disc, " factors ", factor(mE.disc));
print("M_Ep disc: ", mEp.disc, " factors ", factor(mEp.disc));
print("is isomorphic M_E ~ M_Ep? ", nfisisom(mE.pol, mEp.pol));
print("polredbest M_E: ", mE.pol);
print("polredbest M_Ep: ", mEp.pol);
