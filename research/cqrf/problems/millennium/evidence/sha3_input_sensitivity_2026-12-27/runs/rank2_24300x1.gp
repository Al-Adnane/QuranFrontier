default(parisizemax,1000000000);
E=ellinit([0, 0, 0, 0, 225]);
G=[[-6, 3], [6, 21]];
print("LABEL\t24300x1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
