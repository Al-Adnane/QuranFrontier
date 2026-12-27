default(parisizemax,1000000000);
E=ellinit([1, -1, 1, -8373938, 9327029681]);
G=[[1605, 3607], [4245, 222067]];
print("LABEL\t207270bq2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
