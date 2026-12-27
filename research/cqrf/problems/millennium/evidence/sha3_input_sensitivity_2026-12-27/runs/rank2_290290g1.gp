default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -299954, 63206092]);
G=[[658, 11952], [328, 204]];
print("LABEL\t290290g1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
