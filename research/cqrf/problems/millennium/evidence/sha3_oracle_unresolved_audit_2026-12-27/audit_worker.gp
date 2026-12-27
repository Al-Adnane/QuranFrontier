\\ Audit of the 17 oracle-unresolved rank-2 rows.
\\ Recomputes: ellrank on E and E', two-point regulator on E' (saturated),
\\ analytic Sha on E' with the full rank-2 regulator, and the isogeny/regulator
\\ relation to the E side (m = [E'(Q):phi E(Q)] from the recorded descent dims).
\\ Usage: gp -q -s 512M -D parisizemax=4G run_audit.gp
default(realprecision,57);

audit(V)={
  my(lab=V[1], a1=V[2][1], a3=V[2][2], gens=V[3]);
  my(E, Em, vE, P, Pm, rE, iso, Ep, rEp, Epm, vEp, Gpm, Gpm_sat, regEp, regEp_sat,
     lpp, cE, cEp, shaEp, shaE_pred, N, phiP, phiPm, div3, det, detSat, det3, epar);
  E = ellinit([a1,0,a3,0,0]);
  N = ellglobalred(E)[1];
  P = gens[1];
  Em = ellminimalmodel(E, &vE);
  Pm = ellchangepoint(P, vE);
  rE = ellrank(E);
  iso = ellisogeny(E,[0,0]);
  Ep = ellinit(iso[1]);
  rEp = ellrank(Ep);
  Epm = ellminimalmodel(Ep, &vEp);
  Gpm = vector(#rEp[4], i, ellchangepoint(rEp[4][i], vEp));
  regEp = matdet(ellheightmatrix(Epm, Gpm));
  Gpm_sat = if(#rEp[4] >= 2, ellsaturation(Epm, Gpm, 1000), Gpm);
  regEp_sat = if(#rEp[4] >= 2, matdet(ellheightmatrix(Epm, Gpm_sat)), 0);
  lpp = lfun(lfuncreate(Em),1,2)/2;
  cE = ellbsd(Em);
  cEp = ellbsd(Epm);
  shaEp = if(regEp_sat != 0, lpp/(regEp_sat*cEp), 0);
  \\ Reg(E) from the isogeny relation: 9*Reg(E)=m^2*Reg(E'), m=3^dim_sel_phi=9 (recorded descent, excess 0 => no Sha[phi])
  shaE_pred = if(regEp_sat != 0, lpp/(9*regEp_sat*cE), 0);
  phiP = ellisogenyapply(iso[2], P);
  phiPm = ellchangepoint(phiP, vEp);
  div3 = ellisdivisible(Epm, phiPm, 3);
  print(Str("RESULT\t", lab, "\t", a1, "\t", a3, "\t", N,
    "\t", #gens, "\t", rE[1], "\t", rE[2], "\t", #rE[4],
    "\t", rEp[1], "\t", rEp[2], "\t", #rEp[4],
    "\t", Strprintf("%.15g", regEp), "\t", Strprintf("%.15g", regEp_sat),
    "\t", Strprintf("%.15g", lpp), "\t", Strprintf("%.15g", cE), "\t", Strprintf("%.15g", cEp),
    "\t", Strprintf("%.15g", cEp/cE), "\t", Strprintf("%.15g", shaEp), "\t", Strprintf("%.15g", shaE_pred),
    "\t", div3, "\t", if(#rEp[4]>=1, rEp[4][1], []), "\t", if(#rEp[4]>=2, rEp[4][2], [])));
};

{
  my(PAIRS=read("/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_oracle_unresolved_audit_2026-12-27/unresolved_input.gp"));
  for(k=1,#PAIRS,
    iferr(audit(PAIRS[k]), err, print("ERROR\t", PAIRS[k][1], "\t", errname(err), "\t", err))
  );
}
print("#DONE");
quit;
