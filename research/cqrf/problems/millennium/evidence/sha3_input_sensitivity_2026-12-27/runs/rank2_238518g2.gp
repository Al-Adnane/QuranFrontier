default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -5769162, 5335002918]);
G=[[2156671/1521, 76752733/59319], [33361/961, 2134225412/29791]];
print("LABEL\t238518g2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
