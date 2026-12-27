default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -15368, -39360]);
G=[[-32, 664], [130, 340]];
print("LABEL\t477258i1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
