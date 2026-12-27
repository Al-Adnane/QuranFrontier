default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -3516, 81116]);
G=[[34, -14], [31, 19], [35, -21]];
print("LABEL\t201042o1");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
