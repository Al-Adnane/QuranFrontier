default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -49704, 4246646]);
G=[[121, 27], [89, 683]];
print("LABEL\t410410d1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
