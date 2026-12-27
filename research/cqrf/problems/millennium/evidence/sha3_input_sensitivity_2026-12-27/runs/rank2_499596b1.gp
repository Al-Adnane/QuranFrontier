default(parisizemax,1000000000);
E=ellinit([0, 1, 0, -82637, -6836241]);
G=[[1093, 34782], [-230, 237]];
print("LABEL\t499596b1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
