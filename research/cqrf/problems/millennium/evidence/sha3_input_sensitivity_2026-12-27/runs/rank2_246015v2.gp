default(parisizemax,1000000000);
E=ellinit([0, 0, 1, -23862, 4096872]);
G=[[122, 1732], [782, 21532]];
print("LABEL\t246015v2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
