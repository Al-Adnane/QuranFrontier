\\ Local class-group tools for L1 = Q(zeta3) = Q(w), w^2+w+1=0.  Adapted from
\\ the read-only Z/3-nonsplit implementation (ct_setup.gp); independent copy.
L1 = nfinit(w^2 + w + 1);
polL1 = w^2 + w + 1;

\\ uniformizer of prime #idx among primes prs over p
{ct_unif(nf, prs, idx)=
  my(m=matrix(#prs,2));
  for(i=1,#prs, m[i,1]=prs[i]; m[i,2]=if(i==idx,1,0));
  nfbasistoalg(nf, idealappr(nf,m))
}
ct_bidg(nf, pr, p)={my(ee=pr.e, kk=if(p==3, 2*ee+2, 1)); idealstar(nf, idealpow(nf,pr,kk), 1)};
{ct_cubelocg(nf, elt, pr, uni, bid)=
  my(k=nfeltval(nf,elt,pr), u, lg);
  if(k%3, return(0));
  u=elt/uni^k;
  lg=ideallog(nf,u,bid);
  for(i=1,#bid.cyc, if(bid.cyc[i]%3==0 && lg[i]%3!=0, return(0)));
  1
}
\\ tame symbol exponent k in Z/3 at prime pr1 (q != 3)
{ct_tamesymg(a,b,pr1)=
  my(va=nfeltval(L1,a,pr1), vb=nfeltval(L1,b,pr1), N=idealnorm(L1,pr1), q, prk, r, zr);
  q=(-1)^(va*vb)*a^vb/b^va;
  prk=nfmodprinit(L1,pr1);
  r=nfmodpr(L1,q,prk)^((N-1)/3);
  zr=nfmodpr(L1,Mod(w,w^2+w+1),prk);
  for(k=0,2, if(r==zr^k, return(k)));
  error("tame symbol not a cube root of unity")
}
ct_wildHg()=[0,0,0,2;0,0,1,0;0,2,0,0;1,0,0,0];
{ct_gensg(p,pr1,uni1)=
  my(zeta=Mod(w,w^2+w+1), lam, N, prk, g);
  if(p==3,
    lam=1-zeta;
    return([lam, 1-lam, 1-lam^2, 1-lam^3]));
  N=idealnorm(L1,pr1); prk=nfmodprinit(L1,pr1);
  for(u=0,6, for(v=0,6, g=u+v*zeta; if(g!=0 && nfeltval(L1,g,pr1)==0 && nfmodpr(L1,g,prk)^((N-1)/3)!=1, return([uni1,g]))));
  error("no non-cube unit found")
}
{ct_Hmatg(p,gens,pr1)=
  my(n=#gens);
  if(p==3, return(ct_wildHg()));
  matrix(n,n,i,j,ct_tamesymg(gens[i],gens[j],pr1))
}
ct_allexpg(n)=if(n==0,[[]],my(r=ct_allexpg(n-1),o=List()); for(i=1,#r,for(d=0,2,listput(o,concat(r[i],[d])))); Vec(o));
{ct_prodgensg(gens,e)=my(r=Mod(1,w^2+w+1)); for(i=1,#gens, r*=gens[i]^e[i]); r}
\\ local data at p for prime index iw among primes of L1 over p
{ct_localdatag(p, iw=1)=
  my(prs1=idealprimedec(L1,p), n=#prs1);
  if(iw>n, iw=n);
  my(pr1=prs1[iw], uni1=ct_unif(L1,prs1,iw), bid1=ct_bidg(L1,pr1,p), gens=ct_gensg(p,pr1,uni1), H=ct_Hmatg(p,gens,pr1));
  [pr1, uni1, bid1, gens, H, pr1.e*pr1.f, idealnorm(L1,pr1)]
}
\\ unique coordinates of elt in L1_w^* / cubes w.r.t. gens; elt must be nonzero global L1 element
{ct_coordsg(elt, LD)=
  my(pr1=LD[1], uni1=LD[2], bid1=LD[3], gens=LD[4], sol=List(), EX=ct_allexpg(#gens));
  for(i=1,#EX, my(e=EX[i]); if(ct_cubelocg(L1, elt/ct_prodgensg(gens,e), pr1, uni1, bid1), listput(sol,e)));
  Vec(sol)
}
\
\\ class coordinates in L1_w^* / cubes of u+v*w, where u,v are p-adic (t_PADIC) or rationals.
\\ Factors out p^k (k=min valuations) and reduces to global elements of L1.
{ct_classL1qp(u, v, p, LD, N=12)=
  my(k, uu, vv, U, V, c0, cp, res, M);
  u = if(type(u)=="t_PADIC", u, u + O(p^N));
  v = if(type(v)=="t_PADIC", v, v + O(p^N));
  k = min(valuation(u), valuation(v));
  if(k>=N, error("L1p element zero mod p^N"));
  uu = u / p^k; vv = v / p^k;
  U = lift(uu); V = lift(vv);
  c0 = ct_coordsg(Mod(U, polL1) + Mod(V, polL1)*w, LD);
  if(#c0!=1, error("class not unique: ", c0));
  cp = ct_coordsg(Mod(p, polL1), LD);
  if(#cp!=1, error("class of p not unique: ", cp));
  res = vector(#c0[1], i, (c0[1][i] + k*cp[1][i]) % 3);
  res
}
