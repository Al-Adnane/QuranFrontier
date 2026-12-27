default(parisizemax,"2G");
E=ellinit([124,0,239,0,0]);
iso=ellisogeny(E,[0,0]); Ep=ellinit(iso[1]);
print("Ep a-invariants: ",[Ep.a1,Ep.a2,Ep.a3,Ep.a4,Ep.a6]);
print("Ep conductor ",ellglobalred(Ep)[1], " torsion ",elltors(Ep));
r=ellrank(Ep,6); print("ellrank Ep: ",r);
quit;
