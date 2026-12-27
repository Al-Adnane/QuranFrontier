E=ellinit([11,0,630,0,0]); Ep=ellminimalmodel(ellinit(ellisogeny(E,[0,0])[1]));
pr=[2,3,5,7,15679];
for(i=1,5,my(p=pr[i],a=elllocalred(E,p),b=elllocalred(Ep,p));print("p=",p," Kodaira E:",a[2]," c(E)=",a[4]," | E': ",b[2]," c(E')=",b[4]," | p mod 3 = ",p%3));
print("p=15679: |coker phihat on Q_p points| = #mu3(Q_p) * c(E)/c(E') = ",3*elllocalred(E,15679)[4]/elllocalred(Ep,15679)[4]," (valid for p != 3: phihat has unit norm-factor)");
print("real place: not needed (odd degree cubic)");
quit;
