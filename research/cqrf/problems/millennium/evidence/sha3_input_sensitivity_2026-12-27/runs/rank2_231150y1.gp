default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -180181451, 930906851798]);
G=[[10002, 354661], [7602, 18661]];
print("LABEL\t231150y1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
