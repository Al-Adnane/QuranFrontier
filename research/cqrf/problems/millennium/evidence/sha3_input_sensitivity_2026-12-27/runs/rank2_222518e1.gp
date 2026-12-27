default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -916, 10356]);
G=[[38, 156], [-32, -69]];
print("LABEL\t222518e1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
