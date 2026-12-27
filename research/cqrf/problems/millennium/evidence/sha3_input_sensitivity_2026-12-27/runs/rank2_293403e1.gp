default(parisizemax,1000000000);
E=ellinit([0, 1, 1, -3663, 84125]);
G=[[35, 4], [267, 4267]];
print("LABEL\t293403e1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
