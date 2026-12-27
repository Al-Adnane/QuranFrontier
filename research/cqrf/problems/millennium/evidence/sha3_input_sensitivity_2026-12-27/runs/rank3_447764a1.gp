default(parisizemax,1000000000);
E=ellinit([0, 1, 0, -11517, 471871]);
G=[[61, 6], [57, 62], [-79, 946]];
print("LABEL\t447764a1");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
