default(parisizemax,1000000000);
E=ellinit([1, 0, 0, 244, 59536]);
G=[[-24, 212], [16, 252]];
print("LABEL\t321470k1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
