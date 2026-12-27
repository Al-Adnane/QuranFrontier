default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -19721, 1064280]);
G=[[49, 440], [85, 20], [36, 615]];
print("LABEL\t474734e1");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
