\\ E5 3-isogeny Selmer proof=1 audit (PARI/GP 2.19.1)
\\ E5: y^2 - 7xy + 7y = x^3, T = (0,0), E(Q)_tors = Z/3
\\ E': y^2 - 7xy + 7y = x^3 + 245x + 2058
\\ PARI 2.19.1 has no `default(proof, ...)`; unconditional certification
\\ is via bnfcertify(bnfinit(...)) returning 0 (no GRH primes needed).

E = ellinit([-7, 0, 7, 0, 0]);
T = [0, 0];
print("ON_CURVE\t", ellisoncurve(E, T));
print("ORDER\t", ellorder(E, T));

iso = ellisogeny(E, [0, 0]);
Ep = ellinit(iso[1]);
print("E_PRIME\t", [Ep.a1, Ep.a2, Ep.a3, Ep.a4, Ep.a6]);

\\ Cubic etale algebra for the 3-isogeny descent: Q[x]/(x^3 - 7)
K = bnfinit(x^3 - 7);
cert = bnfcertify(K);
print("BNF_CERTIFY\t", cert);
print("BNF_NO\t", K.no);
print("BNF_CYC\t", K.cyc);
print("BNF_REG\t", K.reg);

\\ Local images at p = 2, 3, 7, 19 (deterministic grid, same as sha3_e5_selmer.py)
\\ Output: LOCAL_SAMPLE\tq\tk\ta\tvv\tuu
N = 10;
for(ql = 2, 19, if(isprime(ql),
    maxa = if(ql == 2, 15, if(ql == 3, 26, if(ql == 7, 48, 120)));
    for(k = 0, 3,
        den = (k == 0) ? 1 : ql^k;
        for(a = 0, maxa,
            x = a/den + O(ql^N);
            ys = ellordinate(E, x);
            for(i = 1, #ys,
                if(ys[i] != 0,
                    vv = valuation(ys[i], ql);
                    uu = lift(ys[i] / ql^vv);
                    print("LOCAL_SAMPLE\t", ql, "\t", k, "\t", a, "\t", vv, "\t", uu);
                );
            );
        );
    );
));

\\ Quotient images: apply_iso(P1) = -3*S1, apply_iso(P2) = 3*S2 in saturated E' basis
f1 = iso[2][1]; g1 = iso[2][2]; h1 = iso[2][3];
apply_iso(P) = [subst(subst(f1, x, P[1]), y, P[2]) / subst(h1, x, P[1])^2,
                subst(subst(g1, x, P[1]), y, P[2]) / subst(h1, x, P[1])^3];
P1 = [-7, -7]; P2 = [-14, -56];
S1 = [9, 104]; S2 = [28, -105];
default(parisizemax, 4G);
sat = ellsaturation(Ep, ellrank(Ep, 10)[4], 1000);
print("SAT_INDEX\t", sat[2]);
img1 = apply_iso(P1);
img2 = apply_iso(P2);
print("IMG1\t", img1);
print("IMG2\t", img2);
print("CHECK1\t", img1 == ellmul(Ep, S1, -3));
print("CHECK2\t", img2 == ellmul(Ep, S2, 3));

\\ Rank and generators on E
rk = ellrank(E, 10);
print("RANK\t", rk[2]);
print("GENS\t", rk[4]);

quit;
