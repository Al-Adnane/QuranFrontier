default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -3269178, -7762321692]);
G=[[2682, 51228], [6626, 508052]];
print("LABEL\t284262l2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
