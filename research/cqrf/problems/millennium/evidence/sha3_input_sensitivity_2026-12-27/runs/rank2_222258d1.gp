default(parisizemax,1000000000);
E=ellinit([1, 0, 0, 58307, 135932273]);
G=[[326, 13607], [122, 11975]];
print("LABEL\t222258d1");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
