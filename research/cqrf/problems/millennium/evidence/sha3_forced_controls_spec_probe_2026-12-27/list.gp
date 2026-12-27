read("scan.gp");
listpairs(A0,A1,B0,B1)={my(E,N,Ep,t,w);
 for(a1=A0,A1, for(a3=B0,B1,
  if(!isprim(a1,a3)||a3*(a1^3-27*a3)==0,next);
  E=ellinit([a1,0,a3,0,0]); N=ellglobalred(E)[1];
  if(N<500000||N>10^8,next);
  Ep=ellinit(ellisogeny(E,[0,0])[1]); t=tval(E,Ep,N);
  if(abs(t)>=5, w=ellrootno(E); write(OUTF,a1,"\t",a3,"\t",N,"\t",t,"\t",w))))};
