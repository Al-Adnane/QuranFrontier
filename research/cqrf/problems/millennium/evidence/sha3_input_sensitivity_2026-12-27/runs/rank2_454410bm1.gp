default(parisizemax,1000000000);
E=ellinit([1, -1, 1, -76628, 5125231]);
G=[[-65, 3167], [595, 12737]];
print("LABEL\t454410bm1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
