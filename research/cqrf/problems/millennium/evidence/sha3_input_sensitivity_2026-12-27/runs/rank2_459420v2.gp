default(parisizemax,1000000000);
E=ellinit([0, 1, 0, -198036, 28524420]);
G=[[120, 2550], [336, 174]];
print("LABEL\t459420v2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
