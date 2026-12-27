default(parisizemax,1000000000);
E=ellinit([0, 1, 0, -130650, 19202625]);
G=[[210, 1035], [273, 1989]];
print("LABEL\t304980bd1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
