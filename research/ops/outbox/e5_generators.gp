default(realprecision, 100);
/* E5 short form: y^2 = x^3 + A x + B with A=-3577/48, B=214669/864 */
A = -3577/48;
B = 214669/864;
E_short = ellinit([0, 0, 0, A, B]);
print("E5 short form: y^2 = x^3 + (", A, ")x + (", B, ")");
print("conductor = ", ellglobalred(E_short)[1]);
print();
/* ellrank: free generators */
r = ellrank(E_short, 12);
print("ellrank: ", r);
print();
/* elltors: torsion */
print("elltors: ", elltors(E_short));
print();
/* ellsaturation: 2-saturation check */
G = r[4];
print("free generators: ", G);
print("torsion generator: ", elltors(E_short)[3]);
