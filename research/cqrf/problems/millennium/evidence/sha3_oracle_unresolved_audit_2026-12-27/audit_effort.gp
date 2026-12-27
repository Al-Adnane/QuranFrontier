\\ Second-pass audit: higher-effort ellrank on E and E', direct rank-2 regulators
\\ on both sides where points are available, saturation at 3/1000/10000.
default(realprecision,57);

audit2(V)={
  my(lab=V[1], a1=V[2][1], a3=V[2][2]);
  my(E=ellinit([a1,0,a3,0,0]), Em, vE, Ep, Epm, vEp, iso, rE, rEp,
     GE, GEs, regE, regE_sat, GEp, GEps, regEp, regEp_sat,
     lpp, cE, cEp, shaE, shaEp, sat3E, sat3Ep, satE10k, satEp10k, gE10k, gEp10k);
  Em = ellminimalmodel(E, &vE);
  iso = ellisogeny(E,[0,0]);
  Ep = ellinit(iso[1]);
  Epm = ellminimalmodel(Ep, &vEp);
  lpp = lfun(lfuncreate(Em),1,2)/2;
  cE = ellbsd(Em);
  cEp = ellbsd(Epm);
  rE = ellrank(E, 1);
  rEp = ellrank(Ep, 1);
  GE = vector(#rE[4], i, ellchangepoint(rE[4][i], vE));
  GEp = vector(#rEp[4], i, ellchangepoint(rEp[4][i], vEp));
  regE = if(#GE>=2, matdet(ellheightmatrix(Em, GE)), 0);
  regEp = if(#GEp>=2, matdet(ellheightmatrix(Epm, GEp)), 0);
  if(#GE>=2,
    GEs = ellsaturation(Em, GE, 1000);
    regE_sat = matdet(ellheightmatrix(Em, GEs));
    sat3E = matdet(ellheightmatrix(Em, ellsaturation(Em, GEs, 3)));
    gE10k = ellsaturation(Em, GEs, 10000);
    satE10k = matdet(ellheightmatrix(Em, gE10k)),
    GEs = []; regE_sat = 0; sat3E = 0; satE10k = 0);
  if(#GEp>=2,
    GEps = ellsaturation(Epm, GEp, 1000);
    regEp_sat = matdet(ellheightmatrix(Epm, GEps));
    sat3Ep = matdet(ellheightmatrix(Epm, ellsaturation(Epm, GEps, 3)));
    gEp10k = ellsaturation(Epm, GEps, 10000);
    satEp10k = matdet(ellheightmatrix(Epm, gEp10k)),
    GEps = []; regEp_sat = 0; sat3Ep = 0; satEp10k = 0);
  shaE = if(regE_sat > 0, lpp/(regE_sat*cE), 0);
  shaEp = if(regEp_sat > 0, lpp/(regEp_sat*cEp), 0);
  print(Str("RESULT2\t", lab, "\t", a1, "\t", a3,
    "\t", rE[1], "\t", rE[2], "\t", #rE[4], "\t", Strprintf("%.15g", regE), "\t", Strprintf("%.15g", regE_sat),
    "\t", Strprintf("%.15g", sat3E), "\t", Strprintf("%.15g", satE10k), "\t", Strprintf("%.15g", shaE),
    "\t", rEp[1], "\t", rEp[2], "\t", #rEp[4], "\t", Strprintf("%.15g", regEp), "\t", Strprintf("%.15g", regEp_sat),
    "\t", Strprintf("%.15g", sat3Ep), "\t", Strprintf("%.15g", satEp10k), "\t", Strprintf("%.15g", shaEp)));
};

{
  my(PAIRS=read("/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_oracle_unresolved_audit_2026-12-27/unresolved_input.gp"));
  for(k=1,#PAIRS,
    iferr(audit2(PAIRS[k]), err, print("ERROR\t", PAIRS[k][1], "\t", errname(err), "\t", err))
  );
}
print("#DONE");
quit;
