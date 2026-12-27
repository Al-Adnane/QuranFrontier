\\ Q2 audit spot-checks (sequential, v2).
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
  [E,Ep,iso]
};

print("### 201042o1");
r=setup([1,-1,0,-3516,81116],[37,7]);
E=r[1]; Ep=r[2]; iso=r[3];
print("ISO len: ",#iso,"  type iso[1]: ",type(iso[1]));
gE=ellglobalred(E); gP=ellglobalred(Ep);
print("N: ",gE[1]," ",gP[1],"  uE: ",gE[2],"  uP: ",gP[2]);
print("LOC3E full: ",elllocalred(E,3));
print("LOC3P full: ",elllocalred(Ep,3));
print("TORS E / Ep: ",elltors(E)[2]," / ",elltors(Ep)[2]);

print("### 308691b1");
r=setup([0,0,1,306,2135],[3,55]);
E=r[1]; Ep=r[2];
gE=ellglobalred(E); gP=ellglobalred(Ep);
print("N: ",gE[1]," ",gP[1],"  uE: ",gE[2],"  uP: ",gP[2]);
print("LOC3E full: ",elllocalred(E,3));
print("LOC3P full: ",elllocalred(Ep,3));
print("TORS E / Ep: ",elltors(E)[2]," / ",elltors(Ep)[2]);

print("### 1862a1_E5");
r=setup([-7,0,7,0,0],[0,0]);
E=r[1]; Ep=r[2];
gE=ellglobalred(E); gP=ellglobalred(Ep);
print("N: ",gE[1]," ",gP[1],"  uE: ",gE[2],"  uP: ",gP[2]);
print("LOC3E full: ",elllocalred(E,3));
print("LOC3P full: ",elllocalred(Ep,3));
print("TORS E / Ep: ",elltors(E)[2]," / ",elltors(Ep)[2]);

print("### ctrl_1953g3 (u-scaling direction test)");
r=setup([0,0,1,-771186,260667459],[507,0]);
E=r[1]; Ep=r[2];
gE=ellglobalred(E); gP=ellglobalred(Ep);
uE=gE[2]; uP=gP[2];
print("N: ",gE[1]," ",gP[1],"  uE: ",uE,"  uP: ",uP);
Em=ellminimalmodel(E); Epm=ellminimalmodel(Ep);
print("v3(disc) E: ",valuation(elldiscriminant(E),3),"  Em: ",valuation(elldiscriminant(Em),3));
print("v3(disc) Ep: ",valuation(elldiscriminant(Ep),3),"  Epm: ",valuation(elldiscriminant(Epm),3));
print("LOC3E full: ",elllocalred(E,3));
print("LOC3P full: ",elllocalred(Ep,3));
print("TORS E / Ep: ",elltors(E)[2]," / ",elltors(Ep)[2]);
print("DONE");
