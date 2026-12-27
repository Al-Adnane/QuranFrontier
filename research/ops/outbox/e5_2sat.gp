default(realprecision, 100);
/* E5 short form: y^2 = x^3 + A x + B with A=-3577/48, B=214669/864 */
A = -3577/48;
B = 214669/864;
E_short = ellinit([0, 0, 0, A, B]);
print("E5 short form: y^2 = x^3 + (", A, ")x + (", B, ")");

/* Free generators (rank 2) */
G = [[-119/12, 7/2], [-35/12, 21]];

/* 2-saturation check: for each nonzero mod-2 combo, test if in 2E(Q) */
/* Use PARI's ellsaturation */
print();
print("ellsaturation: ");
s = ellsaturation(E_short, G, 10000);
print("  saturated basis: ", s);
print("  #gens: ", #s);

/* Settle: are the generators saturated? */
/* Check regulator before and after saturation */
H1 = ellheightmatrix(E_short, G);
H2 = ellheightmatrix(E_short, s);
reg_ratio = matdet(H2) / matdet(H1);
print("  regulator ratio = ", reg_ratio);
print("  2-saturated iff ratio = 1");
