default(parisizemax,1000000000);
E=ellinit([0, 1, 0, -3685, 220775]);
G=[[65, 510], [50, 405]];
print("LABEL\t372180a1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
