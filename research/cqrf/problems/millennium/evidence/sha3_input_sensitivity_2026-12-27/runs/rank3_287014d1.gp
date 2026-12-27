default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -37510, 2793012]);
G=[[112, -60], [111, -69], [110, -24]];
print("LABEL\t287014d1");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
