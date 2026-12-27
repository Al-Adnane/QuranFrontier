read("mu3_localtools.gp");
read("r2_fields_only.gp");
pw7 = 1+3*w; pw13 = 1+4*w; pw19 = 2+5*w; pw157 = 1+13*w;
g7 = pw7/subst(pw7,w,w^2); g13 = pw13/subst(pw13,w,w^2); g19 = pw19/subst(pw19,w,w^2); g157 = pw157/subst(pw157,w,w^2);
e1m = Mod(lift(w*g157^2), polL1); e2m = Mod(lift(g7), polL1); e3m = Mod(lift(g13*g157^2), polL1); e4m = Mod(lift(g19*g157^2), polL1);
aList = [e1m,e2m,e3m,e4m];
ps = [3,7,13,19,157,239];
for(k=1,#ps, p=ps[k]; prs1=idealprimedec(L1,p); print("=== p=",p," #primes L1=",#prs1); for(j=1,#prs1, LD=ct_localdatag(p,j); print(" pr1 idx ",j, " root w=", nfmodpr(L1,Mod(w,polL1),nfmodprinit(L1,prs1[j])), " deg=",LD[6], " targets: ", [ct_coordsg(aList[i],LD) | i<-vector(4,i,i)])); );
