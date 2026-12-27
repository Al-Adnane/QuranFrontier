default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -115, -18878]);
G=[[86, 737], [29, 34]];
print("LABEL\t311122c1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
