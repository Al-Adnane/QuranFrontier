default(parisizemax,1000000000);
E=ellinit([0, 1, 1, -4169451, 3275541480]);
G=[[-156, 62627], [1144, 2047]];
print("LABEL\t94705c1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
