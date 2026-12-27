default(parisizemax,1000000000);
E=ellinit([1, -1, 1, -15345374, 23423189357]);
G=[[81, 148891], [-1863, 214339]];
print("LABEL\t471618r2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
