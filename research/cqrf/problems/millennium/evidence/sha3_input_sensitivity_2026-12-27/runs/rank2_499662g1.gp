default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -36717, -2624691]);
G=[[-125, 53], [2202319/8100, 1888854967/729000]];
print("LABEL\t499662g1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
