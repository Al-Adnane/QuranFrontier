default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -145188, 21289744]);
G=[[216, 28], [224, 28], [-24, 4988]];
print("LABEL\t290594f1");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
