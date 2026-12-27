default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -178828, 29093298]);
G=[[244, -90], [214, 690]];
print("LABEL\t155870g1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
