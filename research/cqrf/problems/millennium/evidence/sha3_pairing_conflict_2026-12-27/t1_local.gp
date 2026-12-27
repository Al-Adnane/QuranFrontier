\\ Local Kummer image of E(Qp) -> Qp*/cubes, P=(x,y) |-> y   (phihat-descent; kernel mu_3 of phihat: E'->E)
default(parisizemax,"2G");
ucls(u,p)= if(p==3, znlog(Mod(u,9),Mod(2,9))%3, if(p%3==1, znlog(Mod(u,p),znprimroot(p))%3, 0));
big(p)= (p%3==1 || p==3);
cls(n,p)={my(v=valuation(n,p),u=n/p^v); if(big(p),[v%3,ucls(u,p)],[v%3]);}
sqQp(D,p)={my(v=valuation(D,p),u); if(v%2,return(0)); u=D/p^v; if(p==2,return(u%8==1)); return(kronecker(numerator(u)*denominator(u),p)==1);}
ycl(xx,p)={my(B,D,s,y,v,u); B=11*xx+630; D=B^2+4*xx^3; if(D==0||!sqQp(D,p),return(-1)); s=sqrt(D+O(p^60)); y=(-B+s)/2; v=valuation(y,p); u=lift(y/p^v*Mod(1,p^8)); if(big(p),[v%3,ucls(u,p)],[v%3]);}
images(p,nu)={my(L=List(),c); for(k=-4,5, for(u=1,nu, c=ycl(p^k*u,p); if(type(c)=="t_VEC", listput(L,c)))); listput(L,cls(1/630,p)); Vec(L)}
run(p)={my(nu=if(p<100,60,300),L,d,M,rk); L=images(p,nu); d=if(big(p),2,1); M=matrix(#L,d,i,j,L[i][j]); rk=matrank(Mod(M,3)); print("p=",p," samples=",#L," dim image(y-map)=",rk," of ",d); rk}
run(2);run(3);run(5);run(7);run(15679);
quit;
