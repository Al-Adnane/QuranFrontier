\\ M1 (2026-12-27): high-precision Gram/regulator record for E1-E4. NEW file; does not modify sat.gp/two_exact.gp.
\\ ellinit 5-component; single-line statements only (-f file mode); no ellregulator/ellshafall/ell2descent; no qfminim.
default(realprecision,150);
curves = [[-16,1,65428],[-13,4,66848],[14,1,88024],[19,16,274784]];
for(k=1,4, my(c=curves[k], A=c[1], B=c[2], E=ellinit([0,0,0,A,B]), rk=ellrank(E), G=ellheightmatrix(E,rk[4]), R=matdet(G)); print("=== E", k, ": y^2 = x^3 + (", A, ")x + (", B, ")  N = ", ellglobalred(E)[1]); print("  ellrank = [", rk[1], ",", rk[2], "]  elltors = ", elltors(E)); print("  gens = ", rk[4]); print("  Gram(150dp):"); print(G); print("  Reg(Gamma) = ", R))
