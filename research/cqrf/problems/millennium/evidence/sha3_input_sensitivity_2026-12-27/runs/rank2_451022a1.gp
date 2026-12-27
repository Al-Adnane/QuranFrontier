default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -498570, 136606100]);
G=[[2983/4, 104249/8], [380, 1244]];
print("LABEL\t451022a1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
