default(parisizemax,1000000000);
E=ellinit([1, 0, 1, 1745, 58742]);
G=[[-23, 92], [31, 362]];
print("LABEL\t384978e1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
