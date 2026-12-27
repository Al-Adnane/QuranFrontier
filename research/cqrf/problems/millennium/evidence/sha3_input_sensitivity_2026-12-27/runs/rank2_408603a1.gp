default(parisizemax,1000000000);
E=ellinit([0, 1, 1, -1963, 45928]);
G=[[86, 721], [-52, 100]];
print("LABEL\t408603a1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
