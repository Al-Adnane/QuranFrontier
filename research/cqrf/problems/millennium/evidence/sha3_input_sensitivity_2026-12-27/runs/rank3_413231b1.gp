default(parisizemax,1000000000);
E=ellinit([0, 1, 1, -23777, 1402920]);
G=[[90, 9], [166, 1434], [-176, 408]];
print("LABEL\t413231b1");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
