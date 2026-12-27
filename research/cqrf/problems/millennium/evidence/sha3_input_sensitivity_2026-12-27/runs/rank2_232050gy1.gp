default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -8596263, 9773241417]);
G=[[822, 56709], [2166, 35205]];
print("LABEL\t232050gy1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
