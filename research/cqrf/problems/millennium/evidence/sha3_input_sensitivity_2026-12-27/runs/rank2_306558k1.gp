default(parisizemax,1000000000);
E=ellinit([1, -1, 0, 5028, 62310]);
G=[[97, 1158], [-89/9, 3035/27]];
print("LABEL\t306558k1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
