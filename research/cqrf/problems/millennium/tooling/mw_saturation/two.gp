\\ is R = (xR,yR) in 2E(Q)?  iff x^4 - 2A x^2 - 8B x + A^2 - 4 xR (x^3+A x+B) has a rational root x0 with x0^3+A x0+B a square.
in2E(A, B, R) =
{
  my(E = ellinit([0,0,0,A,B]), xR = R[1], q = x^4 - 2*A*x^2 - 8*B*x + A^2 - 4*xR*(x^3 + A*x + B), rt = polrootsreal(q), res = 0, wit = 0);
  for(i = 1, #rt,
    my(x0 = rt[i]);
    if(type(x0) == "t_INT" || type(x0) == "t_FRAC",
      my(y2 = x0^3 + A*x0 + B, y0);
      if(issquare(y2, &y0) && ellisoncurve(E, [x0, y0]),
        my(Q = [x0, y0]);
        if(ellmul(E, Q, 2) == R || ellmul(E, Q, 2) == ellneg(E, R), res = 1; wit = Q))));
  [res, wit];
}
twoSat(A, B, gens) =
{
  my(E = ellinit([0,0,0,A,B]), allok = 1);
  for(a1 = 0, 1, for(a2 = 0, 1, for(a3 = 0, 1,
    if(a1 + a2 + a3 > 0,
      my(R = elladd(E, elladd(E, ellmul(E, gens[1], a1), ellmul(E, gens[2], a2)), ellmul(E, gens[3], a3)), r = in2E(A, B, R));
      print("  combo (", a1, a2, a3, "): ", if(r[1], Str("IN 2E(Q), witness ", r[2]), "not in 2E(Q)"));
      if(r[1], allok = 0)))));
  allok;
}
{
  my(curves = [[-16, 1, [[-4,1],[-2,5],[0,1]]], [-13, 4, [[-3,4],[-1,4],[0,2]]], [14, 1, [[0,1],[1,4],[4,11]]], [19, 16, [[1,6],[3,10],[28,150]]]]);
  for(k = 1, 4, my(c = curves[k]); print("E", k, ": y^2 = x^3 + (", c[1], ")x + (", c[2], ")  generators ", c[3]); print("  2-saturated? ", twoSat(c[1], c[2], c[3])));
}
