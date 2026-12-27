default(parisizemax,1000000000);
E=ellinit([1, -1, 1, -1262, 177661]);
G=[[29, 391], [145, 1667]];
print("LABEL\t164430f1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
