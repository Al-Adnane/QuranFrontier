read("mu3_localtools.gp");
read("r2_fields_only.gp");
\\ Tangent slopes at S and T (general Weierstrass B: [a1,a2,a3,a4,a6])
a1=124; a2=0; a3=239; a4=-148180; a6=-456082983;
\\ S is in L1; work with L1 elements Mod in w; yS_L1 = (1908775 - 1900171*w)/9, xS=-15376/3
xS_L1 = Mod(-15376/3, polL1);
yS_L1 = Mod((1908775 - 1900171*w)/9, polL1);
mS_L1 = (3*xS_L1^2 + 2*a2*xS_L1 + a4 - a1*yS_L1)/(2*yS_L1 + a1*xS_L1 + a3);
CS_L1 = mS_L1*xS_L1 - yS_L1;
print("mS L1 = ", mS_L1);
print("CS L1 = ", CS_L1);
\\ express mS, CS in 1,w coordinates: lift
lmS = lift(mS_L1); lCS = lift(CS_L1);
print("mS coeffs (1,w): ", polcoeff(lmS,0,-1), " , ", polcoeff(lmS,1));
\\ careful polcoeff usage; use Vec?
print("mS Vec: ", Vec(lmS));
print("CS Vec: ", Vec(lCS));
\pw7 = 1+3*w; pw13 = 1+4*w; pw19 = 2+5*w; pw157 = 1+13*w;
g7 = pw7/subst(pw7,w,w^2); g13 = pw13/subst(pw13,w,w^2); g19 = pw19/subst(pw19,w,w^2); g157 = pw157/subst(pw157,w,w^2);
e1m = Mod(lift(w*g157^2), polL1); e2m = Mod(lift(g7), polL1); e3m = Mod(lift(g13*g157^2), polL1); e4m = Mod(lift(g19*g157^2), polL1);
aList = [e1m,e2m,e3m,e4m];
\ T in M
mT = (3*xT^2 + 2*a2*xT + a4 - a1*yT)/(2*yT + a1*xT + a3);
CT = mT*xT - yT;
print("mT in M = ", mT);
print("CT in M = ", CT);
\\ verify tangent formulas by checking tan_S(S)=0? no; check general slope formula via implicit derivative at S maybe compute symbolic? skip
\\ prime data p=7: pick W and find pr1 below
p=7;
prsM = idealprimedec(M,p); prs1 = idealprimedec(L1,p);
print("prsM count ", #prsM, " prs1 count ", #prs1);
for(iw=1,#prsM, my(W=prsM[iw], found=0); for(j=1,#prs1, my(u1=ct_unif(L1,prs1,j), im=subst(lift(u1),w,zM)); if(nfeltval(M,im,W)>0, print("W ",iw," lies over pr1 idx ",j," root w mod pr1? "))));
for(j=1,#prs1, print("pr1 ",j," w mod pr1 = ", nfmodpr(L1, Mod(w,polL1), nfmodprinit(L1,prs1[j]))));
\\ Local class targets at LD1 for both primes
for(j=1,#prs1, my(LD=ct_localdatag(p,j)); print("pr1 idx ",j," a classes: "); for(k=1,4, print("  a",k," coords ", ct_coordsg(aList[k], LD))));
