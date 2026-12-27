default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -107717, 14239681]);
G=[[172, 813], [242, 1415], [462, 7715]];
print("LABEL\t282286c1");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
