default(parisizemax,1000000000);
E=ellinit([0, 0, 0, -698529, 224697121]);
G=[[479, 63], [488, 171]];
print("LABEL\t464436h2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
