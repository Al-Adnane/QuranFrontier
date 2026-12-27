default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -401967, 97287255]);
G=[[1591/4, 2095/8], [2485/9, 69185/27]];
print("LABEL\t499662g2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
