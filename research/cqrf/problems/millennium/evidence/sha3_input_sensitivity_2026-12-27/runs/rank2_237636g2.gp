default(parisizemax,1000000000);
E=ellinit([0, 0, 0, -256269, 43177741]);
G=[[185, 1449], [425, 3321]];
print("LABEL\t237636g2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
