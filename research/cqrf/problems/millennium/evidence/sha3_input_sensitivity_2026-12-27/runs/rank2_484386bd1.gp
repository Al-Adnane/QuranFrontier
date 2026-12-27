default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -4029792, 3107644416]);
G=[[1116, 240], [1200, -96]];
print("LABEL\t484386bd1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
