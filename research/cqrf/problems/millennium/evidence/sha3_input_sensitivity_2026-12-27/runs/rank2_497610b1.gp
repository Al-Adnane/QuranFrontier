default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -18750, 991470]);
G=[[-23, 1199], [11323/81, 709246/729]];
print("LABEL\t497610b1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
