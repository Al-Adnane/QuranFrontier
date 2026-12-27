\\ coefficient vectors (in x1^{4-k} x2^k) of delta1, delta2 with kappa(2P) = delta1/delta2
deltas(E) = { my(b2=E.b2, b4=E.b4, b6=E.b6, b8=E.b8); [[1, 0, -b4, -2*b6, -b8], [0, 4, b2, 2*b4, b6]]; }
\\ binary resultant of the two quartics: determinant of (A,B) -> A*delta1 + B*delta2, deg-3 forms -> deg-7 forms
binres(E) =
{
  my(D = deltas(E), M = matrix(8,8));
  for(i = 0, 3, for(k = 0, 4, M[1+i, 1+k+i] = D[1][1+k]; M[5+i, 1+k+i] = D[2][1+k]));
  matdet(M);
}
phin(d, A, B) = vector(2, i, sqrt(sum(j = 1, 3, abs(A[i,j])*sqrt(abs(B[j,1])*d[1] + abs(B[j,2])*d[2]))));
\\ Muller-Stumpe Thm 4.2: max_{E(C)} Psi_inf <= c_N
archbound(E, Nmax) =
{
  my(b2 = E.b2/1, b4 = E.b4, b6 = E.b6, f = x^3 + b2/4*x^2 + b4/2*x + b6/4, r = polroots(f), A = matrix(2,3), B = matrix(3,2), d = [1.0,1.0], cN = vector(Nmax));
  for(j = 1, 3,
    my(k = (j%3)+1, l = ((j+1)%3)+1);
    A[1,j] = (2*r[k]*r[l] - b4/2) / (2*(r[j]-r[k])*(r[j]-r[l]));
    A[2,j] = -1 / (2*(r[j]-r[k])*(r[j]-r[l]));
    B[j,1] = 1; B[j,2] = -r[j]);
  for(N = 1, Nmax, d = phin(d, A, B); cN[N] = 4.0^N/(4.0^N-1)*log(max(d[1], d[2])));
  cN;
}
\\ points on y^2+y = x^3-x with h(x) <= H  (x = a/d^2, y = (-d^3 +- c)/(2d^3), c^2 = d^6+4a^3-4ad^4)
pts37(H) =
{
  my(Bd = ceil(exp(H)), L = []);
  for(d = 1, Bd, for(a = -Bd, Bd, if(gcd(a,d) == 1,
    my(c2 = d^6 + 4*a^3 - 4*a*d^4, c);
    if(c2 >= 0 && issquare(c2, &c) && gcd(c,d) == 1,
      forstep(sgn = -1, 1, 2, my(Q = [a/d^2, (-d^3 + sgn*c)/(2*d^3)]); if(ellisoncurve(ellinit([0,0,1,-1,0]), Q), L = concat(L, [Q])))))));
  L;
}
