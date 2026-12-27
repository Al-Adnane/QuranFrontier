default(parisizemax,1000000000);
E=ellinit([0, 0, 1, 0, 4032]);
G=[[42, 279], [14520/49, 1749609/343]];
print("LABEL\t435483e1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
