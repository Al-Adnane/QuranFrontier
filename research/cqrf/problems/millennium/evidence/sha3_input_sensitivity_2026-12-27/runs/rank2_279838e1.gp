default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -5232, 145216]);
G=[[70, 316], [36, 44]];
print("LABEL\t279838e1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
