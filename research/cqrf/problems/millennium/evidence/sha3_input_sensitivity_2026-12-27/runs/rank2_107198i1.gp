default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -572942, 166874116]);
G=[[436, -190], [-348, 18178]];
print("LABEL\t107198i1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
