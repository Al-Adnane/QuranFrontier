tval(E,Ep,N)={my(P=factor(N)[,1]~, s=0, gE=ellglobalred(E), gP=ellglobalred(Ep));
  if(N%3, P=concat(P,[3]));
  for(i=1,#P, s+=valuation(elllocalred(Ep,P[i])[4],3)-valuation(elllocalred(E,P[i])[4],3));
  s + valuation(gP[2][1],3) - valuation(gE[2][1],3)};
isprim(a1,a3)={my(g=gcd(a1,a3),f,p); if(g==1,return(1)); f=factor(g); for(i=1,#f~, p=f[i,1]; if(a1%p==0 && a3%(p^3)==0, return(0))); 1};
scan(A0,A1,B0,B1,step)={my(E,N,Ep,t,w,res=Map(),k);
 for(a1=A0,A1, forstep(a3=B0,B1,step,
  if(!isprim(a1,a3)||a3*(a1^3-27*a3)==0,next);
  E=ellinit([a1,0,a3,0,0]); N=ellglobalred(E)[1];
  Ep=ellinit(ellisogeny(E,[0,0])[1]); t=tval(E,Ep,N);
  w=ellrootno(E);
  k=[abs(t),N>=500000&&N<=10^8,w];
  mapput(res,k,if(mapisdefined(res,k),mapget(res,k),0)+1)));
 res};
