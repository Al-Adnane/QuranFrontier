default(parisizemax,1000000000);
E=ellinit([0, 1, 1, -495051, 133528321]);
G=[[367, 1187], [70572217/1498176, 19259357706163/1833767424]];
print("LABEL\t499985i1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
