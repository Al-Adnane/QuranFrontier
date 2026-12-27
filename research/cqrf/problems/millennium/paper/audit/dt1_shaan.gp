\\ D-T1 recompute: analytic Sha of E (rank 0 or 1) and of E' = E/<T> (rank 0) for every curve of dt1_list.gp.
\\ Output: label  rank  Sha_an(E)  Sha_an(E')  (E' only for rank 0; -1 otherwise)
shaan(E, gens) = {
  my(r = #gens, L, R);
  if(r == 0, L = lfun(E, 1); R = 1, L = lfun(E, 1, 1); R = matdet(ellheightmatrix(E, gens)));
  L / (ellbsd(E) * R);
}
{
forell(e, 1, 2500, my(r = #e[3]); if(r <= 1, my(E = ellinit(e[2]), t = elltors(E)); if(t[1] % 3 == 0,
  my(T = 0, sE, sEp = -1, er1 = -999, er2 = -999);
  for(i = 1, #t[2], my(o = t[2][i]); if(o % 3 == 0 && T == 0, T = ellmul(E, t[3][i], o/3)));
  sE = round(shaan(E, e[3]), &er1);
  if(r == 0, my(Ep = ellinit(ellminimalmodel(ellinit(ellisogeny(E, T)[1])))); sEp = round(shaan(Ep, []), &er2));
  print(e[1], "\t", r, "\t", sE, "\t", sEp, "\t", max(er1, er2)))));
}
quit;
