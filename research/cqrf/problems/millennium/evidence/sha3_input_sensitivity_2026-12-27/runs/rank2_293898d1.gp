default(parisizemax,1000000000);
E=ellinit([1, 0, 1, -102240, 12570760]);
G=[[182, -96], [380, 5160]];
print("LABEL\t293898d1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
