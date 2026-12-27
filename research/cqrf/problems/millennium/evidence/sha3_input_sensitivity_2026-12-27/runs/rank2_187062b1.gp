default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -15338, 739236]);
G=[[88, 226], [70, 64]];
print("LABEL\t187062b1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
