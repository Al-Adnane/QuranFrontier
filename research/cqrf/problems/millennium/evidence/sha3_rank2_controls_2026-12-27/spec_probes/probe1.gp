default(parisize,"1G");
print(version());
print("has ellsaturation: ", #ellsaturation != 0);
found=0;
{for(a1=1,40, for(a3=1,60, if(found>=1,break(2));
  E=ellinit([a1,0,a3,0,0]); if(#E==0,next);
  N=ellglobalred(E)[1]; if(N<500000 || N>5*10^6, next);
  if(ellrootno(E)!=1, next);
  r=ellrank(E,4); if(r[1]>=2,
    found++; print("curve [",a1,",0,",a3,",0,0] N=",N," ellrank=",r[1..3]," gens=",r[4]);
    t=getabstime(); L=lfuninit(E,[1,0,2]); v=lfun(L,1,2); print("L''(1)=",v,"  ms=",getabstime()-t);
    print("ellbsd=",ellbsd(E));
    G=ellsaturation(E,r[4],100); R=matdet(ellheightmatrix(E,G));
    tw=elltors(E)[1];
    print("tors=",tw," "," R=",R);
    print("Sha_an=", (v/2)/(R*ellbsd(E)));
)));}
