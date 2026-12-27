\\ Analytic Sha of E' = E/<T> for all D-T1 curves (rank 0 and 1), using the elldata model and generators of E'
\\ (E' identified with ellidentify). Output: label  rank  label(E')  Sha_an(E')  rounding-error exponent
shaan(E, gens) = {
  my(r = #gens, L, R);
  if(r == 0, L = lfun(E, 1); R = 1, L = lfun(E, 1, 1); R = matdet(ellheightmatrix(E, gens)));
  L / (ellbsd(E) * R);
}
{
forell(e, 1, 2500, my(r = #e[3]); if(r <= 1, my(E = ellinit(e[2]), t = elltors(E)); if(t[1] % 3 == 0,
  my(T = 0, id, f, Ep, s, er = -999);
  for(i = 1, #t[2], my(o = t[2][i]); if(o % 3 == 0 && T == 0, T = ellmul(E, t[3][i], o/3)));
  id = ellidentify(ellinit(ellisogeny(E, T)[1]))[1];
  f = ellsearch(id[1]); Ep = ellinit(f[2]);
  s = round(shaan(Ep, f[3]), &er);
  print(e[1], "\t", r, "\t", id[1], "\t", s, "\t", er, "\t", #f[3]))));
}
quit;
