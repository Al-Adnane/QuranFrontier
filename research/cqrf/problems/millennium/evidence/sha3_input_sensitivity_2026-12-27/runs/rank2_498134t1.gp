default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -585747, 172369441]);
G=[[426, 229], [-16, 13489]];
print("LABEL\t498134t1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
