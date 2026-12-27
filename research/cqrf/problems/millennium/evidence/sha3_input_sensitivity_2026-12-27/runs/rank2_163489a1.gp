default(parisizemax,1000000000);
E=ellinit([0, 1, 1, 3927, 231717]);
G=[[831, 24042], [1195, 41386]];
print("LABEL\t163489a1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
