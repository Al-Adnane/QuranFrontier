default(parisizemax,1000000000);
E=ellinit([0, 1, 1, -27653, 1760766]);
G=[[102, 108], [976, 30090]];
print("LABEL\t429077a1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
