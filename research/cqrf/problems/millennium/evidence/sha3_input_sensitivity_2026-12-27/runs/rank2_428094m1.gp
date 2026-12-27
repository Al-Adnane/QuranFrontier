default(parisizemax,1000000000);
E=ellinit([1, -1, 1, -25829, 1604189]);
G=[[57, 532], [133, 646]];
print("LABEL\t428094m1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
