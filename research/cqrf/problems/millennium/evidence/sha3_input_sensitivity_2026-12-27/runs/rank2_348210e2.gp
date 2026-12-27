default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -62389935, 191847446541]);
G=[[4533, 44241], [3075, 168954]];
print("LABEL\t348210e2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
