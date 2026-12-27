default(parisizemax,1000000000);
E=ellinit([1, 0, 1, 17121, -336028]);
G=[[148, 2259], [291293/16, 156637913/64]];
print("LABEL\t454090a1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
