default(parisizemax,1000000000);
E=ellinit([0, 1, 0, -465196, 122433764]);
G=[[380, 822], [212, 5778]];
print("LABEL\t386340a1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
