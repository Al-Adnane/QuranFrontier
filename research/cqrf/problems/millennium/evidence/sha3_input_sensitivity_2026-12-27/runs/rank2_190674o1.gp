default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -681, 1331]);
G=[[1, 25], [49, 265]];
print("LABEL\t190674o1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
