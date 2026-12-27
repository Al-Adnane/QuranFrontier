default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -1460, 22062]);
G=[[21, 17], [35, 101]];
print("LABEL\t384902a1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
