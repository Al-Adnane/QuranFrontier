default(realprecision, 100);
/* E5: y^2 - 7xy + 7y = x^3 */
A = -3577/48;
B = 214669/864;
E_short = ellinit([0, 0, 0, A, B]);

/* Compute L^(2)(E,1) via ellanalyticrank */
ar = ellanalyticrank(E_short);
print("ellanalyticrank = ", ar);
print("order = ", ar[1]);
print("L^(2)(E,1) / 2! = ", ar[2] / factorial(ar[1]));

/* BSD quotient */
G = [[-119/12, 7/2], [-35/12, 21]];
Reg = matdet(ellheightmatrix(E_short, G));
print("Regulator = ", Reg);

/* Real period: 2*|real(omega1)| */
per = ellperiods(E_short);
Omega = 2*abs(real(per[1]));
print("Omega = ", Omega);

/* Tamagawa product */
print("prod c_p = 6");

/* Torsion order */
print("torsion order = 3");

/* BSD quotient: L^(2)(E,1)/2! * tors^2 / (Omega * Reg * prod c_p) */
quotient = ar[2] / factorial(ar[1]) * 9 / (Omega * Reg * 6);
print("BSD quotient = ", quotient);
print("ellbsd(E) = ", ellbsd(E_short));
