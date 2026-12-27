\\ BSD-conditional analytic Sha for E and E' (rank 2). ellbsd(E) already includes Omega*prod(c_p)/T^2 (do NOT divide by torsion again)
default(parisizemax,"2G"); default(realprecision,60);
E=ellinit([11,0,630,0,0]); R=ellisogeny(E,[0,0]); Ep=ellminimalmodel(ellinit(R[1]));
do(E,name)={my(rk=ellrank(E),G,H,Reg,L,Ls,c,sha,T); G=ellsaturation(E,rk[4],100); H=ellheightmatrix(E,G); Reg=matdet(H);
 L=lfuncreate(E); Ls=lfun(L,1,2)/2; c=ellbsd(E); sha=Ls/(c*Reg); T=elltors(E)[1];
 print(name,": torsion=",T," saturated gens=",G," Reg=",Reg); print(name,": L''(1)/2 = ",Ls," ellbsd=",c); print(name,": analytic Sha (BSD-conditional) = ",sha); 
 print(name,": lfun order check L(1)=",lfun(L,1)," L'(1)=",lfun(L,1,1)); sha}
sE=do(E,"E"); sEp=do(Ep,"E'");
quit;
