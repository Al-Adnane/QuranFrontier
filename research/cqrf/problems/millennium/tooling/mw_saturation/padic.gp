\\ exact M_p = max_{t in Z_p} min(v_p(N(t)), v_p(D(t))) for p | Res, N = t^4-b4 t^2-2b6 t-b8, D = 4t^3+b2 t^2+2b4 t+b6
\\ classes mod p^(v_p(Res)+1): valuation at a point equals the valuation at its representative whenever the latter is < K,
\\ and values >= K are impossible because gcd | Res.
Mp(E, p) =
{
  my(b2 = E.b2, b4 = E.b4, b6 = E.b6, b8 = E.b8, vR = valuation(binres(E), p), K = vR + 1, best = 0, bad = 0, pk = p^K);
  my(N = t -> t^4 - b4*t^2 - 2*b6*t - b8, D = t -> 4*t^3 + b2*t^2 + 2*b4*t + b6);
  if(p^K <= 10^6,
    for(t = 0, pk-1,
      my(vN = valuation(N(t), p), vD = valuation(D(t), p), m = min(vN, vD));
      if(m >= K, bad += 1, if(m > best, best = m)))
  ,
    \\ large p: only t = r + p*u with f(r)=f'(r)=0 mod p can give m>=1; examine u mod p^(K-1) after the structural reduction below
    error("use structural method for large p")
  );
  [best, bad];
}
