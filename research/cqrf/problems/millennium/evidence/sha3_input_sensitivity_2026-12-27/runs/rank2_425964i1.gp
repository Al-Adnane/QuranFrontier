default(parisizemax,1000000000);
E=ellinit([0, 1, 0, -448852, -115831804]);
G=[[-380, 66], [-1531/4, 1617/8]];
print("LABEL\t425964i1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
