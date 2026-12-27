default(parisizemax,1000000000);
E=ellinit([0, 0, 0, 17073, -1883754]);
G=[[87, 510], [82, 260]];
print("LABEL\t358020n1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
