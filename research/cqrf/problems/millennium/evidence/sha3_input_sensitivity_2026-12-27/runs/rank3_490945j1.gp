default(parisizemax,1000000000);
E=ellinit([0, 1, 1, -124271, 16810785]);
G=[[329, 3412], [199, 32], [6699, 547592]];
print("LABEL\t490945j1");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
