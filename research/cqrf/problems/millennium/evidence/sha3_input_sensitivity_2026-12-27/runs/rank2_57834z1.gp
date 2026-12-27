default(parisizemax,1000000000);
E=ellinit([1, -1, 1, -134759, -1219553]);
G=[[379, 1238], [-29, 1646]];
print("LABEL\t57834z1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
