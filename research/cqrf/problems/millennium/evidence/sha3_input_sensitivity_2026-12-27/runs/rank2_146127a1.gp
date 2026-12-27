default(parisizemax,1000000000);
E=ellinit([0, 1, 1, -555229, -46479860]);
G=[[1430, 45670], [-550, 9634]];
print("LABEL\t146127a1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
