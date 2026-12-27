default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -199881, 34443873]);
G=[[252, 45], [12, 5655], [-261, 8424]];
print("LABEL\t240426e2");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
