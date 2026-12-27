read("hdiff.gp"); read("padic.gp");
\\ full proven saturation certificate for E: y^2 = x^3 + A x + B (minimal short model, no rational 2-torsion assumed only for the 2-part check)
certify(A, B) =
{
  my(E = ellinit([0,0,0,A,B]), rk = ellrank(E), gens = rk[4]);
  print("=== E: y^2 = x^3 + (", A, ")x + (", B, ")   N = ", ellglobalred(E)[1], "  Delta = ", E.disc);
  print("ellrank: [", rk[1], ",", rk[2], "]  gens = ", gens);
  my(G = ellheightmatrix(E, gens), RegG = matdet(G));
  print("Gram:"); print(vector(3, i, vector(3, j, precision(G[i,j], 10))));
  print("Reg(Gamma) = ", precision(RegG, 15));
  my(R = binres(E), fa = factor(R), cinf = archbound(E, 10)[10]);
  print("Res = ", R, " = ", fa, "   c_inf = ", precision(cinf, 10));
  my(pad = 0, Mp_list = []);
  for(i = 1, #fa[,1],
    my(p = fa[i,1], vR = fa[i,2], M);
    if(p == 2, M = Mp(E, 2)[1],
      \\ odd p: common roots mod p are double roots of f = x^3+A x+B mod p
      M = 0;
      for(r = 0, p-1,
        if(Mod(r,p)^3 + A*r + B == 0 && Mod(3*r^2 + A, p) == 0,
          my(vf = valuation(r^3 + A*r + B, p), vN = valuation(r^4 - (2*A)*r^2 - (8*B)*r + A^2, p));
          if(vf >= 2, error("double root lifts at p = ", p));
          M = max(M, min(vN, 1))));
      );
    print("  p = ", p, ": v_p(Res) = ", vR, "   M_p = ", M, "   contribution to C: ", precision(M*log(p)/3, 8));
    pad += M*log(p)/3);
  my(C = cinf + pad);
  print("C = ", precision(C, 10), "   e^{2C} = ", precision(exp(2*C), 8), "  e^{C} = ", precision(exp(C), 8));
  \\ finite set
  my(Amax = floor(exp(2*C)), Dmax = floor(exp(C)), cmin = oo, cminP = 0, npts = 0, ntors = 0);
  for(d = 1, Dmax,
    for(a = -Amax, Amax,
      if(gcd(a,d) == 1,
        my(c2 = a^3 + A*a*d^4 + B*d^6, c);
        if(c2 >= 0 && issquare(c2, &c) && gcd(c, d) == 1,
          my(Q1 = [a/d^2, c/d^3]);
          if(ellisoncurve(E, Q1),
            npts += 1; my(hh = ellheight(E, Q1));
            if(hh == 0, ntors += 1, if(hh < cmin, cmin = hh; cminP = Q1));
            if(c != 0, npts += 1; my(hh2 = ellheight(E, [a/d^2, -c/d^3])); if(hh2 < cmin, cmin = hh2; cminP = [a/d^2, -c/d^3])))))));
  print("finite set (|a|<=", Amax, ", d<=", Dmax, "): ", npts, " points, ", ntors, " torsion;  min hhat = ", precision(cmin, 15), " at ", cminP);
  my(c = min(C/2, cmin), Bb = (6/Pi)*sqrt(RegG)/c^1.5);
  print("c_lb = ", precision(c, 15), "   B = (6/pi) sqrt(Reg) / c_lb^{3/2} = ", precision(Bb, 10));
  \\ 2-saturation of the generators by reduction: each nonzero combo mod 2 must be outside 2E(F_p) for some good p
  my(ps = [5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41], ok2 = 1);
  for(a1 = 0, 1, for(a2 = 0, 1, for(a3 = 0, 1,
    if(a1 + a2 + a3 > 0,
      my(Rc = elladd(E, elladd(E, ellmul(E, gens[1], a1), ellmul(E, gens[2], a2)), ellmul(E, gens[3], a3)), excl = 0);
      for(i = 1, #ps, if(!excl,
        my(p = ps[i], Ep = ellinit([0,0,0,A,B]*Mod(1,p)), in2 = 0);
        if(ellglobalred(E)[1] % p != 0 && p != 2,
          for(x = 0, p-1, for(y = 0, p-1,
            if(!in2 && ellisoncurve(Ep, [Mod(x,p), Mod(y,p)]) && ellmul(Ep, [Mod(x,p), Mod(y,p)], 2) == [Mod(numerator(Rc[1]),p)*denominator(Rc[1])^-1, Mod(numerator(Rc[2]),p)*denominator(Rc[2])^-1], in2 = 1))),
          if(!in2, excl = 1))));
      if(!excl, ok2 = 0; print("  combo (", a1, a2, a3, ") NOT excluded by reduction at the tested primes")))));
  print("2-saturation of the generators by reduction: ", if(ok2, "PROVEN (every nonzero mod-2 combo is outside 2E(F_p) for some tested good prime)", "NOT proven"));
  if(ok2, print("==> index of Gamma in E(Q)_free is odd and <= ", precision(Bb, 8), "  =>  ", if(Bb < 3, "index = 1: the generators are a basis", Str("saturate at odd primes <= ", floor(Bb))))));
}
