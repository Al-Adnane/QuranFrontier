\\ u-direction test via b-formula discriminant (elldiscriminant unavailable in this build).
DISC(E) = {
  my(a1,a2,a3,a4,a6,b2,b4,b6,b8);
  a1=E.a1; a2=E.a2; a3=E.a3; a4=E.a4; a6=E.a6;
  b2=a1^2+4*a2; b4=2*a4+a1*a3; b6=a3^2+4*a6;
  b8=a1^2*a6+4*a2*a6-a1*a3*a4+a2*a3^2-a4^2;
  -b2^2*b8-8*b4^3-27*b6^2+9*b2*b4*b6
};
V3(x) = { my(f=factor(x),i); for(i=1,#f~, if(f[i,1]==3, return(f[i,2]))); 0 };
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
gP=ellglobalred(Ep);
ch=gP[2];
print("ch = ",ch);
print("v3(disc Ep working) = ",V3(DISC(Ep)));
Ep2=ellchangecurve(Ep,ch);
print("v3(disc Ep after ellchangecurve(Ep,ch)) = ",V3(DISC(Ep2)));
Epm=ellminimalmodel(Ep);
print("v3(disc Epm minimal) = ",V3(DISC(Epm)));
print("Ep2 == Epm? ", Ep2[1]==Epm[1] && Ep2[2]==Epm[2] && Ep2[3]==Epm[3] && Ep2[4]==Epm[4] && Ep2[5]==Epm[5]);
print("Ep coeffs: ",[Ep.a1,Ep.a2,Ep.a3,Ep.a4,Ep.a6]);
print("Ep2 coeffs: ",[Ep2.a1,Ep2.a2,Ep2.a3,Ep2.a4,Ep2.a6]);
print("Epm coeffs: ",[Epm.a1,Epm.a2,Epm.a3,Epm.a4,Epm.a6]);
print("DONE");
