default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -60859, 5773642]);
G=[[143, -86], [11128/81, 23966/729]];
print("LABEL\t495670f1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
