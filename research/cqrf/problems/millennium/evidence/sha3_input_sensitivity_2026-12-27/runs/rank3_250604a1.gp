default(parisizemax,1000000000);
E=ellinit([0, 1, 0, -76017, 8041744]);
G=[[156, 62], [159, 1], [1148, 37882]];
print("LABEL\t250604a1");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
