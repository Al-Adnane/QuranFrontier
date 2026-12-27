read("mu3_localtools.gp");
read("r2_fields_only.gp");
pw7 = 1+3*w; pw13 = 1+4*w; pw19 = 2+5*w; pw157 = 1+13*w;
g7 = pw7/subst(pw7,w,w^2); g13 = pw13/subst(pw13,w,w^2); g19 = pw19/subst(pw19,w,w^2); g157 = pw157/subst(pw157,w,w^2);
e1m = Mod(lift(w*g157^2), polL1); e2m = Mod(lift(g7), polL1); e3m = Mod(lift(g13*g157^2), polL1); e4m = Mod(lift(g19*g157^2), polL1);
aList = [e1m,e2m,e3m,e4m];
a1c=124; a2c=0; a3c=239; a4c=-148180; a6c=-456082983;
ms0=0; ms1=124; cs0=-1908775/9; cs1=-3819701/9;
mT = (3*xT^2 + 2*a2c*xT + a4c - a1c*yT)/(2*yT + a1c*xT + a3c);
CT = mT*xT - yT;
Trel = rnfisnorminit(polL1, y^3-239, 1);
rnf = rnfinit(L1, y^3-239);
toM(e) = subst(subst(lift(lift(e)), w, zM), y, th);
{lift_b(a)=
  my(r=rnfisnorm(Trel,a), xi, sxi, s2xi, x0);
  if(r[2]!=1, error("obstruction"));
  xi=toM(r[1]);
  sxi=nfgaloisapply(M,gsig,xi); s2xi=nfgaloisapply(M,gsig,sxi);
  x0=sxi*s2xi^2; x0*nfgaloisapply(M,gtau,x0)
}
print("computing b"); bs = vector(4,i,lift_b(aList[i])); print("b done");
{ct_cubelocM(elt,W,uni,bid,p)=
  my(k=nfeltval(M,elt,W), u, lg);
  if(k%3, return(0));
  u=elt/uni^k;
  lg=ideallog(M,u,bid);
  for(i=1,#bid.cyc, if(bid.cyc[i]%3==0 && lg[i]%3!=0, return(0)));
  1
}
{localdataM(p, j1, iwTarget=0)=
  my(prsM=idealprimedec(M,p), prs1=idealprimedec(L1,p), W=0, iwM=0, u1, im, eM, kk, uni, bid, LD1);
  u1=ct_unif(L1,prs1,j1); im=subst(lift(u1),w,zM);
  for(iw=1,#prsM, my(Wc=prsM[iw]); if(nfeltval(M,im,Wc)>0, if(iwTarget==0 || iw==iwTarget, iwM=iw; W=Wc)));
  if(iwM==0, error("no W over pr1"));
  eM=W.e; uni=ct_unif(M,prsM,iwM); kk=if(p==3, 2*eM+2, 1); bid=idealstar(M,idealpow(M,W,kk),1);
  LD1=ct_localdatag(p,j1);
  [W, iwM, uni, bid, LD1, prsM]
}
{rat_xy(x,y,p)=
  my(vx=valuation(x), vy=valuation(y), d=max(0,max(-vx,-vy)), X, Y);
  X=lift(x*p^d); Y=lift(y*p^d);
  [X/p^d, Y/p^d]
}
{findpoint(p, target, LD, N=12, K=3, tries=400)=
  my(xres, x, Delta, s, sg, y, u, v, cl);
  for(it=1,tries,
    if(it<=40, xres=it, xres=random(p^K));
    x = (xres % p^K) + O(p^N);
    Delta = (a1c*x + a3c)^2 + 4*(x^3 + a2c*x^2 + a4c*x + a6c);
    s = iferr(sqrt(Delta), E, 0);
    if(type(s)=="t_PADIC",
      for(sg=0,1,
        y = (-(a1c*x + a3c) + (1-2*sg)*s)/2;
        u = y + cs0 - ms0*x; v = cs1 - ms1*x;
        cl = ct_classL1qp(u, v, p, LD, N);
        if(cl==target, return([x,y]));
      );
    );
  );
  error("point not found p=",p," target=",target)
}
{qp_reps(p)=
  my(u=0, reps=List());
  if(p==3, return([1,2,3,6,9,18,27,54,108])); \\ 3^a*2^b, a,b=0..2
  if(p%3==2, return([1,p,p^2]));
  for(a=2,p-1, if(lift(Mod(a,p))^((p-1)/3)!=1, u=a; break));
  if(u==0, error("no noncube unit"));
  for(b=0,2, for(c=0,2, listput(reps, u^b*p^c)));
  Vec(reps)
}
{row_one(p, irow, j1, N=12, K=3, iwTarget=0)=
  my(LDm=localdataM(p,j1,iwTarget), W=LDm[1], uni=LDm[3], bid=LDm[4], LD=LDm[5], targets, tgt, P, xy, Tval, reps, passes=List(), xiVec, H=LD[5], deg=LD[6], inv=if(deg%3==1,1,2), colvecs, rows=List(), rv, expo, triv);
  targets = [ct_coordsg(aList[i],LD) | i<-vector(4,i,i)];
  tgt = targets[irow][1];
  triv = if(p==3, tgt==[0,0,0,0], tgt==[0,0]);
  if(triv, Tval=1, P=findpoint(p, tgt, LD, N, K); xy=rat_xy(P[1],P[2],p); Tval=xy[2]+CT-mT*xy[1]);
  reps = qp_reps(p);
  for(k=1,#reps, if(ct_cubelocM(Tval*reps[k]/bs[irow], W, uni, bid, p), listput(passes, reps[k])));
  if(#passes==0, error("no xi p=",p," row=",irow));
  colvecs = vector(4,j, my(cc=ct_coordsg(aList[j],LD)); if(#cc!=1, error("col nonunique")); cc[1]);
  for(k=1,#passes, xiVec=ct_classL1qp(passes[k], 0, p, LD, N);
    rv=vector(4,j, expo=0; for(a=1,#xiVec, for(b=1,#xiVec, expo+=xiVec[a]*H[a,b]*colvecs[j][b])); (inv*expo)%3);
    listput(rows, rv);
  );
  for(k=2,#rows, if(rows[k]!=rows[1], error("rows disagree p=",p," row=",irow)));
  [rows[1], Vec(passes), triv, if(triv, 0, P)]
}


{toL2poly(e)=
  my(v1=nfalgtobasis(M,Mod(1,M.pol)), v2=nfalgtobasis(M,th), v3=nfalgtobasis(M,th^2), vv=nfalgtobasis(M,e));
  my(B=matconcat([v1,v2,v3]));
  matinverseimage(B, vv)
}
{evalL2(e, thp)= my(c=toL2poly(e)); c[1] + c[2]*thp + c[3]*thp^2}

setrand(12345);
p=157;
LD=ct_localdatag(p,1);
colvecs=vector(4,j,ct_coordsg(aList[j],LD)[1]);
print("colvecs p157: ",colvecs);
LDm=localdataM(p,1,0);
W=LDm[1]; print("W index ",LDm[2]," e,f=",W.e," ",W.f);
target=colvecs[1];
P=findpoint(p,target,LD,12,3);
print("P=",P);
xy=rat_xy(P[1],P[2],p);
print("xy=",xy);
Tval=xy[2]+CT-mT*xy[1];
print("Tval=",Tval);
reps=qp_reps(p); print("reps: ",reps);
for(k=1,#reps, print("rep ",reps[k]," cube test ",ct_cubelocM(Tval*reps[k]/bs[1],W,LDm[3],LDm[4],p)));
u=P[2]+cs0-ms0*P[1]; v=cs1-ms1*P[1];
print("tanS class P: ",ct_classL1qp(u,v,p,LD,12));
for(k=1,3, my(r0=if(k==1,146,if(k==2,143,25)), thp=r0+O(157^8)); for(jj=1,10, thp=thp-(thp^3-239)/(3*thp^2)); print("root ",r0," err ",thp^3-239); my(bq=evalL2(bs[1],thp), xtq=evalL2(xT,thp), ytq=evalL2(yT,thp)); my(mTq=(3*xtq^2-96*xtq-1248)/(2*ytq)); my(tT=xy[2]-ytq-mTq*(xy[1]-xtq)); print("  bq val ",valuation(bq)," tT val ",valuation(tT)," ratio class ",ct_classL1qp(bq/tT,0,157,LD,12)););
for(iw=1,6, W=idealprimedec(M,157)[iw]; print("W",iw," roots: ",[r | r<-[146,143,25], nfeltval(M, th-r, W)>0]));

LD2=ct_localdatag(157,2);
print("a1 class at pr2: ", ct_coordsg(aList[1],LD2));
u2=P[2]+cs0-ms0*P[1]; v2=cs1-ms1*P[1];
print("tanS class P at pr2: ", ct_classL1qp(u2,v2,157,LD2,12));
\ check local H for P at W3 (root146): need tan_T global approx? evaluate at root? construct from xy coefficients in M instead: Tval already; sigma(Tval)/(tanS*Tval) not simple because tanS only in L1; embed tanS into M using x,y? We can form tanS_M = xy[2] + (CS as M element) - mS_M*xy[1] from global L1 coefficients: cs0+cs1 zM, ms0+ms1 zM.
csM = cs0 + cs1*zM; msM = ms0 + ms1*zM;
tanSM = xy[2] + csM - msM*xy[1];
print("tanSM in M: ", tanSM);
W=LDm[1]; uni=LDm[2]; \ careful LDm got overwritten? LDm from earlier yes
print("local H test sigma(Tval)/(tanSM*Tval): ", ct_cubelocM(nfgaloisapply(M,gsig,Tval)/(tanSM*Tval), W, LDm[3], LDm[4], p));

aM = subst(lift(lift(aList[1])),w,zM);
tanS_M = xy[2] + (cs0+cs1*zM) - (ms0+ms1*zM)*xy[1];
rL2 = bs[1]/Tval;
print("F(P) = ", P[2]^2+(a1c*P[1]+a3c)*P[2]-(P[1]^3+a4c*P[1]+a6c));
prsM=idealprimedec(M,157);
{ for(iw=1,#prsM, my(W=prsM[iw], uni=ct_unif(M,prsM,iw), bid=idealstar(M,idealpow(M,W,1),1)); print("W",iw," cube_b=",ct_cubelocM(nfgaloisapply(M,gsig,bs[1])/(aM*bs[1]),W,uni,bid,157)," cube_t=",ct_cubelocM(nfgaloisapply(M,gsig,Tval)/(tanS_M*Tval),W,uni,bid,157)," cube_r=",ct_cubelocM(nfgaloisapply(M,gsig,rL2)/rL2,W,uni,bid,157))); }

print("tau Tval == Tval? ", nfgaloisapply(M,gtau,Tval)==Tval, " tau b1 ", nfgaloisapply(M,gtau,bs[1])==bs[1]);
my(cb=toL2poly(bs[1])); print("recon b1? ", cb[1]+cb[2]*th+cb[3]*th^2==bs[1]);
{ for(iw=1,#prsM, my(W=prsM[iw]); print("W",iw," roots ",[r | r<-[146,143,25], nfeltval(M, th-r, W)>0], " val b1=",nfeltval(M,bs[1],W)," val Tval=",nfeltval(M,Tval,W)," val r=",nfeltval(M,rL2,W))); }

for(iw=1,6, my(W=prsM[iw], uni=ct_unif(M,prsM,iw), bid=idealstar(M,idealpow(M,W,1),1)); print("W",iw," test cube(2)=",ct_cubelocM(2,W,uni,bid,157)," cube(157^3)=",ct_cubelocM(157^3,W,uni,bid,157)," cube(2^3)=",ct_cubelocM(8,W,uni,bid,157)," cube(157)=",ct_cubelocM(157,W,uni,bid,157)));
print("2^52 mod157 = ", lift(Mod(2,157)^52));
for(k=1,#reps, print("rep ",reps[k]," r/rep cube at W5? ", ct_cubelocM(rL2/reps[k], prsM[5], ct_unif(M,prsM,5), idealstar(M,idealpow(M,prsM[5],1),1), 157)));
