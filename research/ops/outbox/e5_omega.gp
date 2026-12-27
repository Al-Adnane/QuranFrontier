default(realprecision, 100);
/* E5: y^2 - 7xy + 7y = x^3 */
E = ellinit([-7, 0, 7, 0, 0]);
print("ellperiods(E) = ", ellperiods(E));
print();
print("ellbsd(E) = ", ellbsd(E));
