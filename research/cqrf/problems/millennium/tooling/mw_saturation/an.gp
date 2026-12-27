compute(A, B, M, fname) =
{
  my(E = ellinit([0,0,0,A,B]), N = ellglobalred(E)[1], c4 = E.c4, aq = Map(), Acoef = vector(M, i, 1), f);
  forprime(p = 2, M,
    my(ap = p + 1 - ellcard(E, p), pk = p, ak, akm1, akm2, k);
    if (N % p == 0,
      \\ bad prime: multiplicative iff v_p(c4)=0 (a_p = +-1), else additive a_p = 0
      if (valuation(c4, p) > 0, ap = 0);
      ak = ap;
      while (pk <= M, mapput(aq, pk, ak); pk *= p; ak *= ap)
    ,
      akm1 = 1; akm2 = 0; k = 1; pk = p;
      while (pk <= M,
        if (k == 1, ak = ap, ak = ap*akm1 - p*akm2);
        mapput(aq, pk, ak);
        akm2 = akm1; akm1 = ak; pk *= p; k += 1)
    )
  );
  foreach(aq, kv, my(q = kv[1][1], aq_q = kv[1][2]);
    for(m = 1, M \ q, if(m % vecmin(factor(q)[,1]) != 0, Acoef[q*m] *= aq_q))
  );
  f = fileopen(fname, "w");
  for(n = 1, M, filewrite(f, Str(Acoef[n])));
  fileclose(f);
  print("N = ", N, "  Delta = ", E.disc, "  wrote ", fname);
  vector(20, i, Acoef[i])
}
