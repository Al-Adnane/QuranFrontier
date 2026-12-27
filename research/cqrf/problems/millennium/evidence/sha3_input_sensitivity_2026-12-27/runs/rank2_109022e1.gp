default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -520570, 758452140]);
G=[[-1027, 15009], [542309/400, 398173437/8000]];
print("LABEL\t109022e1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
