\\ Setup: E: y^2 + A1 x y + A3 y = x^3, S=(0,0), phi = isogeny with kernel <S>.
\\ Z/3-nonsplit case of van Beek-Fisher Section 2.3.  Variables: x (cubic field L2), z (M = Q(zeta3,theta)).
{ct_init(A1,A3,kx=1,ky=1)=
  E=ellinit([A1,0,A3,0,0]);
  dpol=elldivpol(E,3);
  cx=dpol/x; if(poldegree(cx)!=3 || type(cx)!="t_POL", error("psi3/x not cubic"));
  cx=cx/content(cx);
  if(#factor(cx)[,1]!=1, error("3-division cubic reducible: split case, not Z/3-nonsplit"));
  /* M = splitting field of cx (Galois closure of L2) = L2(zeta3) */
  comp=polcompositum(cx, x^2+x+1);
  pM0=subst(comp[1],x,z);
  Mp=polredbest(pM0,1); /* [newpol, a] with a = root of old pol in new */
  pM=subst(Mp[1],x,z);
  M=nfinit(pM);
  if(poldegree(pM)!=6, error("M not degree 6"));
  /* root of x^2+x+1 and of cx in M */
  zr=nfroots(M, x^2+x+1); zM=zr[1];
  xr=nfroots(M, cx); if(#xr!=3, error("cx does not split in M"));
  xT=xr[kx];
  /* y_T */
  yr=nfroots(M, y^2+(A1*xT+A3)*y - xT^3); if(#yr==0, error("T not in M")); yT=yr[min(ky,#yr)];
  T=[xT,yT]; S=[0,0];
  EM=ellinit([A1,0,A3,0,0], M); /* ell over nf (PARI supports nf curves via ellinit(...,nf)) */
  gal=nfgaloisconj(M);
  1
}

/* ---------- Galois data ---------- */
{ct_galois()=
  my(ap,a2,sgs=[],tau=0);
  gsig=0; gtau=0;
  for(i=1,#gal,
    my(g=gal[i]);
    my(zz=nfgaloisapply(M,g,zM), xx=nfgaloisapply(M,g,xT), yy=nfgaloisapply(M,g,yT));
    if(zz==zM,
      /* element of Gal(M/L1) */
      if(xx==xT, gid=g,
        my(R=elladd(EM,[xT,yT],[0,0]));
        if([xx,yy]==elladd(EM,[xT,yT],ellneg(EM,[0,0])), gsig=g);
        if([xx,yy]==ellneg(EM,R), gsig2=g)));
    if(xx==xT && zz!=zM, gtau=g));
  if(gsig==0, error("no sigma with sigma(T)=T+S"));
  1
}
ct_sig(e)=nfgaloisapply(M,gsig,e);
ct_tau(e)=nfgaloisapply(M,gtau,e);
ct_sig2(e)=ct_sig(ct_sig(e));

/* tangent line at T: y - yT - m (x - xT), m = (3xT^2 - A1 yT)/(2yT + A1 xT + A3) */
{ct_tanT(P,A1,A3)=
  my(m=(3*xT^2-A1*yT)/(2*yT+A1*xT+A3));
  P[2]-yT-m*(P[1]-xT)
}

/* is e (nonzero element of M) a cube in M */
ct_iscubeM(e)=#nfroots(M, x^3-e)>0;
/* element of L1=Q(zM) inside M -> [u,v] with e=u+v*zM, or 0 if not in L1 */
{ct_toL1(e)=
  my(B=matconcat([nfalgtobasis(M,1),nfalgtobasis(M,zM)]), s);
  s=matinverseimage(B, nfalgtobasis(M,e));
  if(#s==0 || s==0&&0, return(0));
  s
}


/* Theorem 2.9 conditions for (a,b), a in Q^*, b in M^*:  returns [c1,c2,c3] booleans */
L1=nfinit(w^2+w+1);
{ct_Hcheck(a,b)=
  my(g=2,c1,c2,c3,Nb,uv);
  c1=ct_iscubeM(b^g/ct_tau(b));
  Nb=b*ct_sig(b)*ct_sig2(b);
  uv=ct_toL1(Nb);
  c2=if(uv==0,0, #nfroots(L1, x^3-(uv[1]+uv[2]*w))>0);
  c3=ct_iscubeM(ct_sig(b)/(a*b));
  [c1,c2,c3]
}

/* ---------- global lift (Theorem 2.11, p=3): N_{L2/Q}(xi)=a (mod rational cubes), b = sigma(xi)^2 sigma^2(xi) ---------- */
{ct_lift(a, extraS=1, mult=1)=
  my(r,al,bq,c,xi,b,tries,ok=0,ex);
  if(L2bnf==0, my(c3=pollead(cx)); cmon=subst(cx*c3^2,x,x/c3); cmon=cmon/pollead(cmon); L2bnf=bnfinit(cmon,1));
  tries=[extraS, 2*3*5*7*11*13, vecprod(primes(10)), vecprod(primes(14)), vecprod(primes(18))];
  for(k=1,#tries,
    r=bnfisnorm(L2bnf, a, tries[k]);
    al=r[1]; bq=r[2];
    if(bq==1, ok=1; break);
    my(cr=sqrtnint(abs(numerator(bq)),3)*sign(bq)/sqrtnint(denominator(bq),3));
    if(cr^3==bq, al=al*cr; ok=1; break));
  if(!ok, error("norm equation not solved: remainder ",bq));
  al=al*mult;
  xi=subst(lift(al), x, pollead(cx)*xT);
  b=ct_sig(xi)^2*ct_sig2(xi);
  [xi,b]
}
L2bnf=0;

/* ---------- local machinery ---------- */
/* uniformizer of prime #idx among primes of nf over p (valuation 1 there, 0 at the others over p) */
{ct_unif(nf, prs, idx)=
  my(m=matrix(#prs,2));
  for(i=1,#prs, m[i,1]=prs[i]; m[i,2]=if(i==idx,1,0));
  nfbasistoalg(nf, idealappr(nf,m))
}
/* cube test of nonzero elt at prime pr (e_w = pr.e) : elt/unif^k must be a cube mod pr^kk */
{ct_cubeloc(nf, elt, pr, uni, bid)=
  my(k=nfeltval(nf,elt,pr), u, lg);
  if(k%3, return(0));
  u=elt/uni^k;
  lg=ideallog(nf,u,bid);
  for(i=1,#bid.cyc, if(bid.cyc[i]%3==0 && lg[i]%3!=0, return(0)));
  1
}
ct_bid(nf, pr, p)={my(ee=pr.e, kk=if(p==3, 2*ee+2, 1)); idealstar(nf, idealpow(nf,pr,kk), 1)};

/* embedding L1 -> M */
ct_L1toM(el)=subst(lift(el), w, zM);

/* tame symbol exponent k in Z/3 for L1 elements a,b at prime pr1 (q != 3): (a,b) = zeta^k, zeta = Mod(w,w^2+w+1) */
{ct_tamesym(a,b,pr1)=
  my(va=nfeltval(L1,a,pr1), vb=nfeltval(L1,b,pr1), N=idealnorm(L1,pr1), q, prk, r, zr);
  q=(-1)^(va*vb)*a^vb/b^va;
  prk=nfmodprinit(L1,pr1);
  r=nfmodpr(L1,q,prk)^((N-1)/3);
  zr=nfmodpr(L1,Mod(w,w^2+w+1),prk);
  for(k=0,2, if(r==zr^k, return(k)));
  error("tame symbol not a cube root of unity")
}

/* ---------- local points: P in E(Q_p) with tan_S(P)=y = a*s^3; returns list of [x0,y,s] ---------- */
{ct_findpts(a,p,A1,A3,want=1,r=70)=
  my(out=List(),t,f,rts,x0,s,seen=Map());
  for(kk=0,4, my(k=if(kk%2==0,-kk/2,(kk+1)/2));
    for(sn=1,80, for(sg=0,1,
      s=(-1)^sg*sn*p^k; t=a*s^3;
      f=x^3-A1*t*x-(t^2+A3*t);
      rts=polrootspadic(f,p,r);
      for(i=1,#rts, x0=lift(rts[i]);
        if(x0==0, next);
        my(key=[x0,t]); listput(out,[x0,t,s]);
        if(#out>=want, return(Vec(out)))))));
  Vec(out)
}

/* ---------- local term ---------- */
{ct_wildH()=[0,0,0,2;0,0,1,0;0,2,0,0;1,0,0,0]}
{ct_gens(p,pr1,uni1)=
  my(zeta=Mod(w,w^2+w+1), lam, N, prk, g);
  if(p==3,
    lam=1-zeta;
    return([lam, 1-lam, 1-lam^2, 1-lam^3]));
  N=idealnorm(L1,pr1); prk=nfmodprinit(L1,pr1);
  for(u=0,6, for(v=0,6, g=u+v*zeta; if(g!=0 && nfeltval(L1,g,pr1)==0 &&
     nfmodpr(L1,g,prk)^((N-1)/3)!=1, return([uni1,g]))));
  error("no non-cube unit found")
}
{ct_Hmat(p,gens,pr1)=
  my(n=#gens);
  if(p==3, return(ct_wildH()));
  matrix(n,n,i,j,ct_tamesym(gens[i],gens[j],pr1))
}
/* all exponent vectors */
ct_allexp(n)=if(n==0,[[]],my(r=ct_allexp(n-1),o=List()); for(i=1,#r,for(d=0,2,listput(o,concat(r[i],[d])))); Vec(o));
{ct_prodgens(gens,e)=my(r=Mod(1,w^2+w+1)); for(i=1,#gens, r*=gens[i]^e[i]); r}

/* local setup for prime p and index iw of the prime of M */
{ct_localdata(p,iw=1)=
  my(prsM=idealprimedec(M,p), prs1=idealprimedec(L1,p), W=prsM[iw], i1=0, d=List());
  for(j=1,#prs1,
    my(u1=ct_unif(L1,prs1,j), im=ct_L1toM(u1));
    if(nfeltval(M,im,W)>0, i1=j));
  if(i1==0, error("no prime of L1 below W"));
  my(pr1=prs1[i1], uni1=ct_unif(L1,prs1,i1), uniM=ct_unif(M,prsM,iw));
  my(gens=ct_gens(p,pr1,uni1));
  [W, pr1, uniM, uni1, ct_bid(M,W,p), ct_bid(L1,pr1,p), gens, ct_Hmat(p,gens,pr1), idealnorm(L1,pr1)==p^(pr1.f)*1, pr1.e*pr1.f]
}

/* coordinates (all exponent vectors) of an L1 element modulo cubes at pr1 (w.r.t. gens) */
{ct_coordsL1(elt, LD)=
  my(pr1=LD[2],uni1=LD[4],bid1=LD[6],gens=LD[7],sol=List());
  my(EX=ct_allexp(#gens));
  for(i=1,#EX, if(ct_cubeloc(L1, elt/ct_prodgens(gens,EX[i]), pr1, uni1, bid1), listput(sol,EX[i])));
  Vec(sol)
}
/* solutions e with c/prod(gens^e) a cube in M_W */
{ct_coordsM(c, LD)=
  my(W=LD[1],uniM=LD[3],bidM=LD[5],gens=LD[7],sol=List());
  my(EX=ct_allexp(#gens));
  for(i=1,#EX, if(ct_cubeloc(M, c/ct_L1toM(ct_prodgens(gens,EX[i])), W, uniM, bidM), listput(sol,EX[i])));
  Vec(sol)
}

/* local pairing matrix at p: rows i = classes x_i (via lifts bs[i]), cols j = y_j = al[j].
   returns [matrix mod 3, info]; info lists multiplicity of xi solutions and consistency flags */
{ct_place(p,A1,A3,al,bs,ay=0,iw=1,pt=1)=
  if(ay==0, ay=al);
  my(LD=ct_localdata(p,iw), n=#al, T=matrix(#al,#ay), info=List(), H=LD[8], deg=LD[10], inv=if(deg%3==1,1,2));
  my(m=#ay, fy=vector(m,j,ct_coordsL1(ay[j],LD)));
  for(j=1,m, if(#fy[j]!=1, error("y class coords not unique at ",p,": ",fy[j])));
  for(i=1,n,
    my(pts=ct_findpts(al[i],p,A1,A3,pt), P, z, c, sol);
    if(#pts<pt, error("no local point for class ",al[i]," at p=",p));
    P=pts[pt];
    z=ct_tanT([P[1],P[2]],A1,A3);
    c=bs[i]/z;
    sol=ct_coordsM(c,LD);
    if(#sol==0, error("no xi found for class ",al[i]," at p=",p));
    my(vals=vector(#sol,k,vector(m,j,(sol[k]*H*fy[j][1]~)%3)));
    for(k=2,#sol, if(vals[k]!=vals[1], listput(info,["solutions disagree",al[i],p,sol,vals])));
    for(j=1,m, T[i,j]=(inv*vals[1][j])%3);
    listput(info,[p,al[i],#sol]));
  [T,Vec(info),LD[10]]
}

/* ---------- global driver ---------- */
/* primes where some b_i has valuation not = 0 mod 3 at some prime of M */
{ct_extra_primes(bs)=
  my(ps=List(),fa,pr,ex);
  for(i=1,#bs, fa=idealfactor(M,bs[i]);
    for(k=1,#fa[,1], pr=fa[k,1]; ex=fa[k,2];
      if(ex%3!=0, listput(ps,pr.p))));
  Set(Vec(ps))
}
/* global matrix = sum of local terms over plist (S) U extra primes U check primes (check primes must give 0) */
{ct_global(A1,A3,al,bs,Sprimes,ay=0,iw=1,pt=1,verbose=1)=
  if(ay==0, ay=al);
  my(ex=ct_extra_primes(bs), pl=setunion(Set(Sprimes),ex), tot=matrix(#al,#ay), res, loc=List());
  for(k=1,#pl, my(p=pl[k]);
    res=ct_place(p,A1,A3,al,bs,ay,min(iw,#idealprimedec(M,p)),pt);
    tot+=res[1]; listput(loc,[p,res[1],res[2],res[3]]);
    if(verbose, print("  p=",p," local ",res[1]," deg=",res[3],if(#res[2]>0&&type(res[2][1][1])=="t_STR"," DISAGREE","")); ));
  [tot%3, Vec(loc), ex]
}
