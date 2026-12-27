default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -19332, -302112]);
G=[[388, 6912], [-308/9, 15700/27]];
print("LABEL\t257526c2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
