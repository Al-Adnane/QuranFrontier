default(parisizemax,1000000000);
E=ellinit([0, 0, 1, -29010, 1917495]);
G=[[105, 170], [7298289/4, 19716579901/8]];
print("LABEL\t487827a2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
