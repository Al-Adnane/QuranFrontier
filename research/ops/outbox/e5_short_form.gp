default(realprecision, 100);
/* E5 short form: y^2 = x^3 + A x + B with A=-3577/48, B=214669/864 */
A = -3577/48;
B = 214669/864;
E_short = ellinit([0, 0, 0, A, B]);
print("E5 short form: y^2 = x^3 + (", A, ")x + (", B, ")");
print("conductor = ", ellglobalred(E_short)[1]);
print("discriminant = ", E_short.disc);
print("c4 = ", E_short.c4);
print("c6 = ", E_short.c6);
print();
/* Check torsion points in short form */
T_short = ellinit([0, 0, 0, A, B]);
print("Total torsion: ", elltors(T_short));
