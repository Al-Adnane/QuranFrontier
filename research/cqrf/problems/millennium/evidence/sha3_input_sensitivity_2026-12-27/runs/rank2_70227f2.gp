default(parisizemax,1000000000);
E=ellinit([0, 0, 1, 0, 5852]);
G=[[-18, 4], [297/16, 7051/64]];
print("LABEL\t70227f2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
