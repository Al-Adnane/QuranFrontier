E = ellinit([124,0,239,0,0]);
print("E: ", E);
print("E minimal? ", ellminimalmodel(E));
T3 = elltors(E);
print("torsion E: ", T3);
psi3 = elldivpol(E,3);
print("psi3(E) factored: ", factor(psi3));
Eprime = ellisogeny(E, [0,0]);
print("ellisogeny(E,[0,0]) = ", Eprime);
