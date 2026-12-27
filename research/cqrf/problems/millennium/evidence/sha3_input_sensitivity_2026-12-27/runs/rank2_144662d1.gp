default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -5688, 164096]);
G=[[10, 324], [220, 2984]];
print("LABEL\t144662d1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
