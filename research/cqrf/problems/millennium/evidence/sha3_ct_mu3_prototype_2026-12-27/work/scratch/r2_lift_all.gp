read("r2_fields_only.gp");
Trel = rnfisnorminit(polL1, y^3-239, 1);
rnf = rnfinit(L1, y^3-239);
toM(e) = subst(subst(lift(lift(e)), w, zM), y, th);
aList = [e1m,e2m,e3m,e4m];
for(i=1,4, my(t=getwalltime(), a=aList[i], r=rnfisnorm(Trel,a), xi=toM(r[1]), sxi=nfgaloisapply(M,gsig,xi), s2xi=nfgaloisapply(M,gsig,sxi), x0, b); print("class ",i," rnfisnorm ms=",getwalltime()-t," q=",r[2]," normok=",rnfeltnorm(rnf,r[1])==a); x0=sxi*s2xi^2; b=x0*nfgaloisapply(M,gtau,x0); print("  b computed ms total=",getwalltime()-t," tau fixes=",nfgaloisapply(M,gtau,b)==b, " b=", b); print("  Hcond1 tau(a)/a^2 cube? "); my(xM=subst(lift(lift(a)),w,zM)); print("   ", #nfroots(M, x^3 - nfgaloisapply(M,gtau,xM)/xM^2)); print("  Hcond3 sigma(b)/(ab) cube? ", #nfroots(M, x^3 - nfgaloisapply(M,gsig,b)/(xM*b))); print("  normM(Q) b = ", norm(b)); );
