E=ellinit([0+11,0,630,0,0]);
r=ellisogeny(E,[0,0]); Ep=ellinit(r[1]); Em=ellminimalmodel(Ep);
print("E  c4,c6,disc: ",E.c4," ",E.c6," ",factor(E.disc));
print("E' (raw) a-invariants ",Ep[1..5]);
print("E' minimal ",Em[1..5]," c4,c6=",Em.c4," ",Em.c6," disc ",factor(Em.disc)," cond ",ellglobalred(Em)[1]);
print("j(E)=",E.j,"\nj(E')=",Em.j);
print("rank bound / gens E: ",ellrank(E));
G=[ellgenerators(E)]; print("ellgenerators E (mwrank-based if available): ",ellgenerators(E));
quit;
