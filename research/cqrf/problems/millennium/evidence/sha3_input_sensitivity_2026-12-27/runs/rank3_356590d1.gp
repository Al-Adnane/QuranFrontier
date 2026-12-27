default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -2708, 61518]);
G=[[39, 105], [27, 77], [-61, 5]];
print("LABEL\t356590d1");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
