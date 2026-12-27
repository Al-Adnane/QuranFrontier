default(parisizemax,1000000000);
E=ellinit([1, 0, 1, 9050, 631820]);
G=[[-53, 89], [-32, 572]];
print("LABEL\t468258b1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
