default(parisizemax,1000000000);
E=ellinit([1, -1, 0, -2321955, 3691916901]);
G=[[450, 52101], [-842, 71481]];
print("LABEL\t319770a2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
