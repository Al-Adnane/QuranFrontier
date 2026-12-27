default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -525623, 148244649]);
G=[[406, 1141], [490, 2653]];
print("LABEL\t374514v1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
