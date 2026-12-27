default(parisizemax,1000000000);
E=ellinit([0, 1, 1, -24075, 1448031]);
G=[[-145, 1382], [135, 822]];
print("LABEL\t445165l1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
