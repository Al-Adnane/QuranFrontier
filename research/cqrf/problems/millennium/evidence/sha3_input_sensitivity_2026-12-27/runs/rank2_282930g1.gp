default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -1955, 41025]);
G=[[40, 145], [-30, 285]];
print("LABEL\t282930g1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
