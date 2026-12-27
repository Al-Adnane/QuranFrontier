\\ Rank-0 oracle: analytic Sha of E and E' = E/<T>, BSD-conditional. Sha_an = L(E_min,1) / ellbsd(E_min) (regulator 1; ellbsd includes the torsion factor).
\\ gp -q -s 512M -D parisizemax=4G
default(realprecision,38);
sha0(E)={my(Em=ellminimalmodel(E),L=lfun(Em,1),c=ellbsd(Em)); [L,c,L/c]};
curve(a1,a3)=ellinit([a1,0,a3,0,0]);
one(a1,a3)={my(E=curve(a1,a3),N=ellglobalred(E)[1],rk=ellrank(E),iso=ellisogeny(E,[0,0]),Ep=ellinit(iso[1]),A,B,rkp);
  A=sha0(E); B=sha0(Ep); rkp=ellrank(Ep);
  [N,ellrootno(E),rk[1],rk[2],rkp[1],rkp[2],A[1],A[3],B[1],B[3]]};
