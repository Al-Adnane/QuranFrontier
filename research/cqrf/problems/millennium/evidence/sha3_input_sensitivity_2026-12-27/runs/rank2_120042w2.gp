default(parisizemax,1000000000);
E=ellinit([1, -1, 1, -59510, 5583493]);
G=[[133, 23], [151, 77]];
print("LABEL\t120042w2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
