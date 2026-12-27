default(parisizemax,1000000000);
E=ellinit([0, 1, 0, -2873, 58312]);
G=[[31, 1], [29, 15], [43, 127]];
print("LABEL\t310868a1");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
