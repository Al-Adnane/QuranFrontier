default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -259461, 28051353]);
G=[[522, 5625], [-23, 5843]];
print("LABEL\t386514a2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
