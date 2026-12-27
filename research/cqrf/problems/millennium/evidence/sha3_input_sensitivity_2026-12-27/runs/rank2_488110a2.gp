default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -638999, 70689666]);
G=[[798, 7913], [-456, 16577]];
print("LABEL\t488110a2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
