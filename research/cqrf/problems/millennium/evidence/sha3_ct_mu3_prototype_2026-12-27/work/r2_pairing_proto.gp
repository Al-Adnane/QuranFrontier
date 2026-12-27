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

print("computing b lifts for 4 Selmer basis classes");
bs = vector(4,i,lift_b(aList[i]));
print("b lifts done");
{ for(i=1,4, my(xM=subst(lift(lift(aList[i])),w,zM), b=bs[i]); print("b",i,": normM(Q)= ", norm(b), " tau(a)/a^2 cube? ", #nfroots(M,x^3-nfgaloisapply(M,gtau,xM)/xM^2)>0, " sigma(b)/(ab) cube? ", #nfroots(M,x^3-nfgaloisapply(M,gsig,b)/(xM*b))>0)); }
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
  for(a=2,p-1, if(u==0 && lift(Mod(a,p)^((p-1)/3))!=1, u=a));
  if(u==0, error("no noncube unit"));
  for(b=0,2, for(c=0,2, listput(reps, u^b*p^c)));
  Vec(reps)
}
{row_one(p, irow, j1, N=12, K=3, iwTarget=0)=
  my(LDm=localdataM(p,j1,iwTarget), W=LDm[1], uni=LDm[3], bid=LDm[4], LD=LDm[5], targets, tgt, P, xy, Tval, reps, passes=List(), xiVec, H=LD[5], deg=LD[6], inv=if(deg%3==1,1,2), colvecs, rows=List(), rv, expo, triv);
  targets = [ct_coordsg(aList[i],LD) | i<-vector(4,i,i)];
  tgt = targets[irow][1];
  triv = if(p==3, tgt==[0,0,0,0], tgt==[0,0]);
  if(triv, Tval=1, P=findpoint(p, tgt, LD, N, K);
    my(Fp=P[2]^2+(a1c*P[1]+a3c)*P[2]-(P[1]^3+a2c*P[1]^2+a4c*P[1]+a6c));
    if(valuation(Fp)< N-3, error("curve check failed p=",p," val=",valuation(Fp)));
    xy=rat_xy(P[1],P[2],p); Tval=xy[2]+CT-mT*xy[1]);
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

setrand(12345);
{
ps = [3,7,13,19,157,239];
tot = matrix(4,4);
for(pi=1,#ps,
  p = ps[pi];
  LD = ct_localdatag(p,1);
  colvecs = vector(4,j, ct_coordsg(aList[j],LD)[1]);
  allzero = 1;
  for(j=1,4, if(colvecs[j]!=[0,0] && colvecs[j]!=[0,0,0,0], allzero=0));
  print("=== p=",p," colvecs=",colvecs," allzero=",allzero);
  t0 = getwalltime();
  if(allzero,
    print("  local matrix zero (all columns trivial)");
  ,
    Mrows = matrix(4,4);
    for(i=1,4,
      res = row_one(p, i, 1, if(p==3,18,12), 3, 0);
      Mrows[i,] = res[1];
      print("  row ",i," = ",res[1]," passes=",res[2]," triv=",res[3], if(!res[3], concat(" x=",res[4][1]), ""));
    );
    tot += Mrows;
    print("  matrix p=",p,": ", Mrows);
  );
  print("  ms=",getwalltime()-t0);
);
T3 = tot%3;
print("TOTAL matrix mod3 = ", T3);
Tm = T3*Mod(1,3); print("alternating? ", Tm == -mattranspose(Tm));
Tm = T3*Mod(1,3);
print("rank over F3 = ", matrank(Tm));
print("kernel basis (columns) = ", matker(Tm));
IMG = [[0,1,1,2],[0,2,2,1],[1,0,2,2],[1,1,0,1],[1,2,1,0],[2,0,1,1],[2,1,2,0],[2,2,0,2]];
allker=1; for(k=1,#IMG, my(v=IMG[k]); if(vector(4,i, sum(j=1,4, T3[i,j]*v[j]))%3 != [0,0,0,0], allker=0));
print("all 8 nonzero image-of-E'(Q) classes in kernel? ", allker);
rep1=[0,2,0,0]; rep2=[1,0,2,0];
print("Sha rep coordinates in basis: rep1=(0,2,0,0), rep2=(1,0,2,0)");
print("<rep1,rep2> mod3 = ", (rep1*T3*(rep2~))%3);
print("<rep1,rep1> mod3 = ", (rep1*T3*(rep1~))%3, " <rep2,rep2> mod3 = ", (rep2*T3*(rep2~))%3);
}
