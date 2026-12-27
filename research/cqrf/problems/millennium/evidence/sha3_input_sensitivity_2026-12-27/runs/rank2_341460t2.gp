default(parisizemax,1000000000);
E=ellinit([0, 0, 0, -1601472, 780008164]);
G=[[488, 10710], [740, 378]];
print("LABEL\t341460t2");
print("SAT10000\t", ellsaturation(E,G,10000));
r=ellrank(E,12); print("RANK\t",r[1]," ",r[2]," ",r[3]);
