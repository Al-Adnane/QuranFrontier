default(parisizemax,1000000000);
E=ellinit([0, 1, 0, -33893, 2373639]);
G=[[97, 90], [385, 6822]];
print("LABEL\t113268a1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
