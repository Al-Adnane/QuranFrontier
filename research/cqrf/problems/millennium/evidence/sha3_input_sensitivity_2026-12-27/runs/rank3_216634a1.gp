default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -1282, 36036]);
G=[[36, 174], [26, 130], [20, 126]];
print("LABEL\t216634a1");
print("SAT10000\t", ellsaturation(E,G,10000));
print("SAT100000\t", ellsaturation(E,G,100000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
