default(parisizemax,1000000000);
E=ellinit([1, -1, 1, -176360, 25949099]);
G=[[333, 1849], [13, 4857]];
print("LABEL\t160398h2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
