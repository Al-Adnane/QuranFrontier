default(parisizemax,1000000000);
E=ellinit([0, 0, 0, -10143, 449542]);
G=[[-109, 510], [66, 260]];
print("LABEL\t437580c1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
