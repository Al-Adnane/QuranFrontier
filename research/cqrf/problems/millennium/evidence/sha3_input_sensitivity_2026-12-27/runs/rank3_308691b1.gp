default(parisizemax,1000000000);
E=ellinit([0, 0, 1, 306, 2135]);
G=[[-3, 34], [15, 100], [21, 133]];
print("LABEL\t308691b1");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
