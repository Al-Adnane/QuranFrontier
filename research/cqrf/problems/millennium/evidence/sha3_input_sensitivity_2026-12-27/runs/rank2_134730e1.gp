default(parisizemax,1000000000);
E=ellinit([1, -1, 1, 410047, -169942319]);
G=[[343, 3140], [415, 8252]];
print("LABEL\t134730e1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
