default(parisizemax,1000000000);
E=ellinit([1, 0, 1, 25594, -1035448]);
G=[[45, 433], [41113/81, 8525557/729]];
print("LABEL\t319542b1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
