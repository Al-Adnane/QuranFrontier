default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -2397, 46965]);
G=[[-26, 315], [-5, 245]];
print("LABEL\t183654k1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
