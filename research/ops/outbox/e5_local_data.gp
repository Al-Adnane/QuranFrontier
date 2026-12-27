default(realprecision, 100);
/* E5: y^2 - 7xy + 7y = x^3, N=1862, T=(0,0) */
E = ellinit([-7, 0, 7, 0, 0]);
print("=== E5 local data ===");
print("conductor = ", ellglobalred(E)[1]);
print("discriminant = ", E.disc);
print("torsion = ", elltors(E));
print();
print("=== Tamagawa numbers ===");
print("p=2: ", elllocalred(E, 2));
print("p=3: ", elllocalred(E, 3));
print("p=7: ", elllocalred(E, 7));
print("p=19: ", elllocalred(E, 19));
print();
print("=== Tamagawa product ===");
print("prod c_p = ", 2*1*3*1, "= ", 2*1*3*1);
print();
print("=== Real period ===");
print("ellperiods(E) = ", ellperiods(E));
