default(parisizemax,1000000000);
E=ellinit([0, 0, 0, -559944, 161274241]);
G=[[420, 431], [14, 12387]];
print("LABEL\t248868a1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
