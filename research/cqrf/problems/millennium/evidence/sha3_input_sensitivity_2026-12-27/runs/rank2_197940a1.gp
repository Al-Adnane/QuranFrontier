default(parisizemax,1000000000);
E=ellinit([0, 1, 0, -3230, 69225]);
G=[[30, 15], [28, 39]];
print("LABEL\t197940a1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
