default(realprecision, 100);
/* E5: y^2 - 7xy + 7y = x^3 */
A = -3577/48;
B = 214669/864;
E_short = ellinit([0, 0, 0, A, B]);
print("E5 short form: y^2 = x^3 + (", A, ")x + (", B, ")");

/* Free generators */
G = [[-119/12, 7/2], [-35/12, 21]];

/* Height matrix */
print();
print("Height matrix: ", ellheightmatrix(E_short, G));
print("Regulator = ", matdet(ellheightmatrix(E_short, G)));

/* Real period: 2*|real(omega1)| for connected E(R) */
per = ellperiods(E_short);
w1 = per[1];
print();
print("omega1 = ", w1);
print("omega2 = ", per[2]);
print("real period (2*|real(omega1)|) = ", 2*abs(real(w1)));
print("ellperiods(E_short) = ", ellperiods(E_short));
