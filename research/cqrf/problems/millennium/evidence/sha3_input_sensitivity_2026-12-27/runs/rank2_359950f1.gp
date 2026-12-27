default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -6701, 210448]);
G=[[46, -14], [1432, 53391]];
print("LABEL\t359950f1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
