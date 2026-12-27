default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -25702, 1791716]);
G=[[116, 554], [92, 410]];
print("LABEL\t352938k1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
