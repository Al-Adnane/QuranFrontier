default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -128547, 1836122499]);
G=[[1191, 57468], [20731/25, 5941956/125]];
print("LABEL\t499698k4");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
