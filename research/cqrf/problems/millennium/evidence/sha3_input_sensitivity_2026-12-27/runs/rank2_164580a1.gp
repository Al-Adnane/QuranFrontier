default(parisizemax,1000000000);
E=ellinit([0, 1, 0, 4075, -311625]);
G=[[49, 90], [58, 351]];
print("LABEL\t164580a1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
