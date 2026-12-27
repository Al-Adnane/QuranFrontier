default(parisizemax,1000000000);
E=ellinit([0, 0, 0, -396495, 96095862]);
G=[[379, 514], [3526/9, 25498/27]];
print("LABEL\t288468a1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
