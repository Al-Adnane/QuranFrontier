default(parisizemax,1000000000);
E=ellinit([1, -1, 1, -18569, 4323977]);
G=[[199, 2812], [1375, 50076]];
print("LABEL\t222642b1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
