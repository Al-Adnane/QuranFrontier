\\ u-scaling direction test for ctrl_1953g3 (sequential).
setup(a,T) = {
  my(E1,s,E2,d,E3,E,iso,Ep);
  E1=ellchangecurve(ellinit(a),[1,T[1],0,T[2]]);
  s=E1.a4/E1.a3;
  E2=ellchangecurve(E1,[1,0,s,0]);
  d=denominator(E2.a1)*denominator(E2.a3);
  E3=ellchangecurve(E2,[1/d,0,0,0]);
  E=ellinit([E3.a1,0,E3.a3,0,0]);
  iso=ellisogeny(E,[0,0]);
  Ep=ellinit(iso[1]);
  [E,Ep]
};
r=setup([0,0,1,-771186,260667459],[507,0]);
E=r[1]; Ep=r[2];
gE=ellglobalred(E); gP=ellglobalred(Ep);
print("uE vec: ",gE[2]);
print("uP vec: ",gP[2]);
dE=elldiscriminant(E); dP=elldiscriminant(Ep);
fE=factor(dE); fP=factor(dP);
print("disc E factor3: ", select(f->f[1]==3, fE));
print("disc Ep factor3: ", select(f->f[1]==3, fP));
Em=ellminimalmodel(E); Epm=ellminimalmodel(Ep);
print("disc Em factor3: ", select(f->f[1]==3, factor(elldiscriminant(Em))));
print("disc Epm factor3: ", select(f->f[1]==3, factor(elldiscriminant(Epm))));
print("Ep coeffs: ", Ep.a1,Ep.a2,Ep.a3,Ep.a4,Ep.a6);
print("Epm coeffs: ", Epm.a1,Epm.a2,Epm.a3,Epm.a4,Epm.a6);
print("DONE");
