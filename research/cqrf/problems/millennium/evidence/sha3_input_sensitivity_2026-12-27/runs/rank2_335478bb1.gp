default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -924072, 343449216]);
G=[[720, 6816], [564, 1044]];
print("LABEL\t335478bb1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
