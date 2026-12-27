default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -897171, 327309641]);
G=[[520, 829], [2084, 85591]];
print("LABEL\t265842a2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
