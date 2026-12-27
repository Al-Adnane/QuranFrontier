default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -1599316, 778417170]);
G=[[969, 11295], [721, 135], [745, 375]];
print("LABEL\t479446c1");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
