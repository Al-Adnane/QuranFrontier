default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -8513, 227017]);
G=[[-2, 495], [-54, 755]];
print("LABEL\t202150a1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
