default(parisizemax,1000000000);
E=ellinit([1, 0, 0, -11338, 464676]);
G=[[60, 6], [-28, 886]];
print("LABEL\t45074e1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
