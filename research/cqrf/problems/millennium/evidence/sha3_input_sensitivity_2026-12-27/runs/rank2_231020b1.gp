default(parisizemax,1000000000);
E=ellinit([0, 1, 0, 8870, -29775]);
G=[[10, 245], [20, 395]];
print("LABEL\t231020b1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
