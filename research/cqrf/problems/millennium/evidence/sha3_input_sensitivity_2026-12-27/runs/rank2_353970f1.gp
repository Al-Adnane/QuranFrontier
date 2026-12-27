default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -3075, -37855]);
G=[[-47, 58], [68, 219]];
print("LABEL\t353970f1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
