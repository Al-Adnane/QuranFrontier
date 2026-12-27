\\ Exact rational-root 2-descent test for R in 2E(Q), E: y^2 = x^3 + A x + B.
\\ Replaces two.gp's polrootsreal/type check, which cannot see a rational root
\\ because polrootsreal returns t_REAL.
in2E_exact(A, B, R) =
{
  my(E = ellinit([0,0,0,A,B]), q, fac, res = 0, wit = 0);
  q = x^4 - 2*A*x^2 - 8*B*x + A^2 - 4*R[1]*(x^3 + A*x + B);
  fac = factor(q);
  for(i = 1, #fac~,
    my(f = fac[i,1]);
    if(poldegree(f) == 1,
      my(x0 = -subst(f, x, 0) / polcoeff(f, 1));
      my(y2 = x0^3 + A*x0 + B);
      my(num = numerator(y2), den = denominator(y2), sn, sd);
      if(num >= 0 && issquare(num, &sn) && issquare(den, &sd),
        my(y0 = sn / sd, Q = [x0, y0]);
        if(ellmul(E, Q, 2) == R || ellmul(E, Q, 2) == ellneg(E, R),
          res = 1; wit = Q))));
  [res, wit];
}

twoSat_exact(A, B, gens) =
{
  my(E = ellinit([0,0,0,A,B]), allok = 1);
  for(a1 = 0, 1, for(a2 = 0, 1, for(a3 = 0, 1,
    if(a1 + a2 + a3 > 0,
      my(R = elladd(E, elladd(E, ellmul(E, gens[1], a1), ellmul(E, gens[2], a2)), ellmul(E, gens[3], a3)), r = in2E_exact(A, B, R));
      print("  combo (", a1, a2, a3, "): ", if(r[1], Str("IN 2E(Q), witness ", r[2]), "not in 2E(Q)"));
      if(r[1], allok = 0)))));
  allok;
}

{
  my(curves = [[-16, 1, [[-4,1],[-2,5],[0,1]]], [-13, 4, [[-3,4],[-1,4],[0,2]]], [14, 1, [[0,1],[1,4],[4,11]]], [19, 16, [[1,6],[3,10],[28,150]]]]);
  for(k = 1, 4, my(c = curves[k]); print("E", k, ": y^2 = x^3 + (", c[1], ")x + (", c[2], ")  generators ", c[3]); print("  2-saturated exact? ", twoSat_exact(c[1], c[2], c[3])));
}
