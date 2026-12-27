default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -8324, 467166]);
G=[[-102, 558], [101, 761]];
print("LABEL\t83230h1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
