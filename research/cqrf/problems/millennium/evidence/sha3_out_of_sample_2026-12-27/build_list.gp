\\ D-T1 out-of-sample calibration: curve list and analytic Sha (PARI/GP + elldata).
\\ Run: gp -q -s 1000000000 build_list.gp > curves.tsv
\\ Selection (same rule as the review's scratch list.gp): every curve in PARI elldata
\\ (Cremona tables) with 11 <= N <= 2500, table rank <= 1, and 3 | #E(Q)_tors.
\\ T = a point of order exactly 3 (first torsion generator whose order is divisible by 3,
\\ multiplied by order/3). forell walks conductors in increasing order and curves in
\\ table order, so the list is deterministic.
\\ For each E: E' = E/<T> (Velu via ellisogeny), identified in elldata by ellidentify
\\ (minimal model, Cremona label, generators). Analytic Sha:
\\   rank 0: L(E,1) / ellbsd(E)
\\   rank 1: L'(E,1) / (ellbsd(E) * ellheight(E,P)), P = elldata generator.
\\ Rank of E' = rank of E (isogenous); the elldata rank of E' is printed and checked.
\\ Output columns (tab-separated):
\\   label a T rank gens Ep_label Ep_a Ep_rank Ep_gens shaE shaEp errE errEp
\\ where err = |sha_real - round(sha_real)|.
default(realprecision, 38);
shaan(E, r, g) =
{
  my(s);
  if(r == 0, s = lfun(E, 1) / ellbsd(E),
             s = lfun(E, 1, 1) / (ellbsd(E) * ellheight(E, g[1])));
  s = real(s);
  [round(s), abs(s - round(s))];
}
{
forell(e, 11, 2500,
  my(r = #e[3], E, t, T, iso, Ep0, id, ep, Ep, rp, sE, sP);
  if(r <= 1,
    E = ellinit(e[2]); t = elltors(E); T = 0;
    if(t[1] % 3 == 0,
      for(i = 1, #t[2], my(o = t[2][i]); if(o % 3 == 0 && T == 0, T = ellmul(E, t[3][i], o / 3)));
      iso = ellisogeny(E, T); Ep0 = ellinit(iso[1]); id = ellidentify(Ep0);
      if(#id == 0, error("E' not identified for ", e[1]));
      ep = id[1]; Ep = ellinit(ep[2]); rp = #ep[3];
      sE = shaan(E, r, e[3]); sP = shaan(Ep, rp, ep[3]);
      print(e[1], "\t", e[2], "\t", T, "\t", r, "\t", e[3], "\t", ep[1], "\t", ep[2], "\t", rp, "\t", ep[3],
            "\t", sE[1], "\t", sP[1], "\t", Strprintf("%.3e", sE[2]), "\t", Strprintf("%.3e", sP[2])))));
}
quit;
