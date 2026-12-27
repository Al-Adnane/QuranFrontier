default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -7425, 1139492]);
G=[[47, 922], [-125, 406], [176, 2212]];
print("LABEL\t307622b1");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
