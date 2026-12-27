default(parisizemax,1000000000);
E=ellinit([1, -1, 1, -6134018, 5854300481]);
G=[[1443, 1735], [897, 32311]];
print("LABEL\t499590ck2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
