\\ Final high-precision resolution values for the 17 oracle-unresolved rows.
\\ E' side: ellrank(Ep), effort fallback 1, saturation B=1000, full 2x2 regulator,
\\   analytic Sha_an(E') = (L''(1)/2)/(Reg(E')*ellbsd(E')).
\\ E side: when ellrank(E, effort=0) gives two points, compute direct regulator/Sha;
\\   otherwise the value is derived by the isogeny relation 9*Reg(E)=m^2*Reg(E'), m=9
\\   from the recorded descent (dim Sel^phi=2, dim Sel^phihat=1, excess 0), c(E')=9*c(E).
default(realprecision,57);

resolve(V)={
  my(lab=V[1], a1=V[2][1], a3=V[2][2]);
  my(E=ellinit([a1,0,a3,0,0]), Em, vE, Ep, Epm, vEp, iso, rEp, rE,
     GEp, GE, regEp, regE, lpp, cE, cEp, shaEp, shaE, shaE_pred, nEp, nE, dEp, dE, dEpE);
  Em = ellminimalmodel(E, &vE);
  iso = ellisogeny(E,[0,0]); Ep = ellinit(iso[1]); Epm = ellminimalmodel(Ep, &vEp);
  lpp = lfun(lfuncreate(Em),1,2)/2; cE = ellbsd(Em); cEp = ellbsd(Epm);
  rEp = ellrank(Ep);
  if(#rEp[4] < 2, rEp = ellrank(Ep, 1));
  nEp = #rEp[4];
  GEp = [ellchangepoint(rEp[4][i], vEp) | i <- [1..#rEp[4]]];
  if(#GEp >= 2,
    GEp = ellsaturation(Epm, GEp, 1000);
    regEp = matdet(ellheightmatrix(Epm, GEp)),
    regEp = 0);
  rE = ellrank(E);
  nE = #rE[4];
  GE = [ellchangepoint(rE[4][i], vE) | i <- [1..#rE[4]]];
  if(#GE >= 2,
    GE = ellsaturation(Em, GE, 1000);
    regE = matdet(ellheightmatrix(Em, GE)),
    regE = 0);
  shaEp = if(regEp > 0, lpp/(regEp*cEp), 0);
  shaE = if(regE > 0, lpp/(regE*cE), 0);
  shaE_pred = if(regEp > 0, lpp/(9*regEp*cE), 0);
  dEp = if(shaEp > 0, abs(shaEp - round(shaEp)), -1);
  dE = if(shaE > 0, abs(shaE - round(shaE)), -1);
  dEpE = if(shaE_pred > 0, abs(shaE_pred - round(shaE_pred)), -1);
  print(Str("FINAL\t", lab, "\t", a1, "\t", a3,
    "\t", nEp, "\t", Strprintf("%.40f", shaEp), "\t", Strprintf("%.6g", dEp),
    "\t", nE, "\t", Strprintf("%.40f", shaE), "\t", Strprintf("%.6g", dE),
    "\t", Strprintf("%.40f", shaE_pred), "\t", Strprintf("%.6g", dEpE),
    "\t", Strprintf("%.15g", regEp), "\t", Strprintf("%.15g", regE),
    "\t", Strprintf("%.15g", cEp/cE)));
};

{
  my(PAIRS=read("/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_oracle_unresolved_audit_2026-12-27/unresolved_input.gp"));
  for(k=1,#PAIRS,
    iferr(resolve(PAIRS[k]), err, print("ERROR\t", PAIRS[k][1], "\t", errname(err), "\t", err))
  );
}
print("#DONE");
quit;
