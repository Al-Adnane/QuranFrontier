default(parisizemax,1000000000);
E=ellinit([0, 1, 1, -1255, 98909]);
G=[[51, 412], [389/4, 7611/8]];
print("LABEL\t84695c1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
