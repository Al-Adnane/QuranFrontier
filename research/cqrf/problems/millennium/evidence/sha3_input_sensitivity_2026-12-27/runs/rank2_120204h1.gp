default(parisizemax,1000000000);
E=ellinit([0, 0, 0, -684, 6921]);
G=[[19, 28], [15, 6]];
print("LABEL\t120204h1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
