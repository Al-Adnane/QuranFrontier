\\ Test Q in phi(E(Qp)) for sampled Q in E'(Qp). phi(x,y)=( (x^3+6930x+396900)/x^2 , g/x^3 ), E' model [11,0,630,-34650,-3616830]
default(parisizemax,"2G");
sqQp(D,p)={my(v=valuation(D,p),u); if(v%2,return(0)); u=D/p^v; if(p==2,return(u%8==1)); return(kronecker(numerator(u)*denominator(u),p)==1);}
a1=11;a3=630;
\\ E'(Qp) abscissae X' (rational); curve: y^2+11 X y + 630 y = X^3 + 0*X^2 -34650 X -3616830
rhs(X)=X^3-34650*X-3616830;
inphi(Xp,p)={my(pol,rts,x0,B,D); \\ x^3 - X' x^2 + 6930 x + 396900 = 0 ; roots in Qp with y in Qp
  pol=x^3-Xp*x^2+6930*x+396900;
  rts=polrootspadic(pol,p,30);
  for(i=1,#rts, x0=rts[i]; \\ need y in Qp: disc of E at x0
     my(xr=lift(x0)); \\ x0 known mod p^30 (could be p-adic with valuation); use rational approx
     B=11*xr+630; D=B^2+4*xr^3; if(D==0, return(1)); if(sqQp(D,p), return(1)));
  0}
run(p,nu)={my(tot=0,inn=0,B,D,Xp); for(k=-3,4, for(u=1,nu, Xp=p^k*u; B=11*Xp+630; D=B^2+4*(Xp^3-34650*Xp-3616830); if(D==0||!sqQp(D,p),next); tot++; inn+=inphi(Xp,p))); print("p=",p," sampled E'(Qp) pts=",tot," in phi(E(Qp))=",inn," fraction=",inn/tot+0.); [tot,inn]}
run(2,3000);run(3,200);run(5,600);run(7,300);run(15679,600);
quit;
