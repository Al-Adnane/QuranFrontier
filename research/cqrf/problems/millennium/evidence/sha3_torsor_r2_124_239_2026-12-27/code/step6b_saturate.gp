default(parisizemax,"2G");
E=ellinit([124,0,239,0,0]); iso=ellisogeny(E,[0,0]); Ep=ellinit(iso[1]);
G1=[-7575/4,1597587/8]; G2=[305369/64,74596141/512];
S=ellsaturation(Ep,[G1,G2],3); print("saturation at 3 of <G1',G2'>: ",S);
GE=[[-478,57121],[2868,57121]];
Ge=[ellisogenyapply(iso[2],GE[1]),ellisogenyapply(iso[2],GE[2])]; print("phi(E gens): ",Ge);
S2=ellsaturation(Ep,Ge,3); print("saturation at 3 of phi(E gens): ",S2);
print("regulators: Ep gens ",matdet(ellheightmatrix(Ep,[G1,G2]))," phiE gens ",matdet(ellheightmatrix(Ep,Ge)), " saturated: ", matdet(ellheightmatrix(Ep,S2)));
quit;
