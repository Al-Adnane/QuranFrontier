default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -2150, 98532]);
G=[[54, 348], [34, 238]];
print("LABEL\t496290l1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
