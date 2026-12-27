default(parisizemax,1000000000);
E=ellinit([0, 0, 0, -65877, 6508021]);
G=[[47, 1875], [132, 335]];
print("LABEL\t251460x1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
