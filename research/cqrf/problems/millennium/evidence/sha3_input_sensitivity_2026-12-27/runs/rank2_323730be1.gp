default(parisizemax,1000000000);
E=ellinit([1, -1, 1, -190973, 32220397]);
G=[[253, 98], [4165/16, 11519/64]];
print("LABEL\t323730be1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
