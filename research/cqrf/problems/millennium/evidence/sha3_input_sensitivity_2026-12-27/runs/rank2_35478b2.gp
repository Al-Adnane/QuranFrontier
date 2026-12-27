default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -2202, 18044]);
G=[[-29, 253], [115, 1072]];
print("LABEL\t35478b2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
