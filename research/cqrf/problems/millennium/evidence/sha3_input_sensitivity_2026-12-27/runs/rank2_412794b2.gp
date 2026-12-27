default(parisizemax,1000000000);
E=ellinit([1, -1, 0, 1515519, 2039756013]);
G=[[414, 52119], [7254, 624627]];
print("LABEL\t412794b2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
