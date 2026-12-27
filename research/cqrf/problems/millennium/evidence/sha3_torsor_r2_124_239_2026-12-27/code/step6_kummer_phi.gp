\\ Kummer map E'(Q) -> H^1(Q,E[phi]) as K-class: u(Q') = (sum_i zeta^i v1(P_i))^3, P_i the three points of phi^{-1}(Q'), v1=y/x.
default(parisizemax,"2G");
\p 300
a1=124;a3=239;
E=ellinit([124,0,239,0,0]); iso=ellisogeny(E,[0,0]); Ep=ellinit(iso[1]);
f=iso[2][1]; g=iso[2][2]; h=iso[2][3];
zc=exp(2*Pi*I/3);
\\ note: here 'I' is the imaginary unit (allowed); the shell guidance about I applies to variable names
fibre(Q)={my(xs,res=List(),xq=Q[1],yq=Q[2],pol,rts,y2);
  pol=subst(f,'y,0)-xq*subst(h,'y,0)^2; \\ f,h are polynomials in x
  rts=polroots(pol);
  for(i=1,#rts, my(x=rts[i]);
    my(ys=polroots(Pol([1,a1*x+a3,-x^3],'z)));
    for(j=1,2, my(y=ys[j]); my(hv=subst(subst(h,'x,x),'y,y)); my(gv=subst(subst(g,'x,x),'y,y)); my(fv=subst(subst(f,'x,x),'y,y));
      if(abs(gv/hv^3-yq)<1e-60*(1+abs(yq)), listput(res,[x,y]))));
  Vec(res)};
kclass(Q)={my(F=fibre(Q),P0,P1,P2,R,u);
  if(#F!=3, error("fibre size ",#F));
  P0=F[1]; P1=elladd(E,P0,[0,0]);
  \\ order check: P1 should be one of fibre
  P2=elladd(E,P1,[0,0]);
  R=0; my(Ps=[P0,P1,P2]);
  for(i=0,2, R+=zc^i*Ps[i+1][2]/Ps[i+1][1]);
  u=R^3; \\ u = A + B*zeta
  my(B=imag(u)/imag(zc), A=real(u)-B*real(zc));
  [A,B]};
rec(x)=bestappr(x, 10^60);
G1=[-7575/4,1597587/8]; G2=[305369/64,74596141/512];
print("on curve: ",ellisoncurve(Ep,G1),ellisoncurve(Ep,G2));
{
for(m=0,2, for(n=0,2, if(m==0&&n==0,next);
  Q=elladd(Ep,ellmul(Ep,G1,m),ellmul(Ep,G2,n));
  c=kclass(Q); u=[rec(c[1]),rec(c[2])];
  print("m,n=",m,",",n," u(Q')=",u," N=",u[1]^2-u[1]*u[2]+u[2]^2, "  (digits resid ",abs(c[1]-u[1])+abs(c[2]-u[2]),")")));
}
\\ image of E(Q) under phi should be trivial class
GE=[[-478,57121],[2868,57121]];
for(i=1,2, Q=ellisogenyapply(iso[2],GE[i]); c=kclass(Q); print("phi(G",i,") class: ",[rec(c[1]),rec(c[2])]));
\\ saturated generators of E'(Q) (step6b)
H1=[-363,29530]; H2=[1835,21837];
print("H on curve: ",ellisoncurve(Ep,H1),ellisoncurve(Ep,H2));
{
for(m=0,2, for(n=0,2, if(m==0&&n==0,next);
  Q=elladd(Ep,ellmul(Ep,H1,m),ellmul(Ep,H2,n));
  c=kclass(Q); u=[rec(c[1]),rec(c[2])];
  print("H m,n=",m,",",n," u(Q')=",u," N=",u[1]^2-u[1]*u[2]+u[2]^2, "  (digits resid ",abs(c[1]-u[1])+abs(c[2]-u[2]),")")));
}
quit;
