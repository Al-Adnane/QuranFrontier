\\ E'(Q)/phi(E(Q)) and the cubic field attached to a point of E'(Q) not in phi(E(Q))
default(parisizemax,"2G");
E=ellinit([11,0,630,0,0]); R=ellisogeny(E,[0,0]); Ep=ellinit(R[1]); 
Em=ellminimalmodel(Ep,&w);
rk=ellrank(Em); G=ellsaturation(Em,rk[4],100); print("E' gens (min model) saturated: ",G);
Gp=vector(2,i,ellchangepointinv(G[i],w)); print("E' gens in model ",Ep[1..5],": ",Gp);
print("on curve: ",ellisoncurve(Ep,Gp[1]),ellisoncurve(Ep,Gp[2]));
F=polsubcyclo(15679,3); print("cyclic cubic field of conductor 15679: ",F," disc=",nfdisc(F)," =15679^2? ",nfdisc(F)==15679^2);
chk(a,b)={my(Q,X,pol,f,d); Q=elladd(Ep,ellmul(Ep,Gp[1],a),ellmul(Ep,Gp[2],b)); X=Q[1]; pol=x^3-X*x^2+6930*x+396900; pol=pol*denominator(content(pol)); f=factor(pol);
 if(#f[,1]>1, print("(a,b)=(",a,",",b,") fibre polynomial splits over Q, degrees ",apply(poldegree,f[,1]~)), d=nfdisc(pol); print("(a,b)=(",a,",",b,") fibre poly irreducible; field disc=",factor(d)," disc(pol) square? ",issquare(poldisc(pol))," isomorphic to F_15679? ",nfisisom(pol,F)!=0));}
chk(1,0);chk(0,1);chk(1,1);chk(1,2);chk(2,0);chk(0,2);chk(2,2);chk(2,1);
quit;
