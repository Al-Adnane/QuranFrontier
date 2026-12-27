default(parisizemax,1000000000);
E=ellinit([0, 0, 1, -270030, 54009000]);
G=[[1257/4, 3439/8], [-10986/25, 1171287/125]];
print("LABEL\t24003f3");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
