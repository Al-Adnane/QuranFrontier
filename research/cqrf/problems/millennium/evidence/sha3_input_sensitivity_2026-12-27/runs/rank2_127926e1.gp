default(parisizemax,1000000000);
E=ellinit([1, -1, 0, 309, 10403]);
G=[[-17, 4], [91, 841]];
print("LABEL\t127926e1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
