/* generic validation battery: needs globals A1,A3,Sp,al (list of Selmer generators), pointcls (list of exponent vectors of known point classes, may be []) */
npass=0; nfail=0;
chk(name,cond)={ if(cond, npass++, nfail++); print(if(cond,"PASS ","FAIL "),name); }
{ct_battery(A1,A3,Sp,al,pointcls,cl,chk_primes)=
  my(n=#al, bs0, G, fu, us, bsu, Gu, b, r, e, pred, rc, predc, Gk, bs, Gp);
  ct_init(A1,A3,1,1); ct_galois(); L2bnf=0;
  bs0=vector(n,i,ct_lift(al[i])[2]);
  for(i=1,n, chk(Str("H-conditions (Thm 2.9) for lift of a=",al[i]," : ",ct_Hcheck(al[i],bs0[i])), ct_Hcheck(al[i],bs0[i])==[1,1,1]));
  G=ct_global(A1,A3,al,bs0,Sp,0,1,1,0)[1];
  print("BASE MATRIX (rows x, cols y): ",G);
  chk("alternating: diagonal 0 and antisymmetric", vecmax(vector(n,i,G[i,i]))==0 && (G+G~)%3==0*G);
  print("rank over F_3: ", matrank(G*Mod(1,3)));
  for(k=1,#pointcls, my(v=pointcls[k]); chk(Str("point class ",v," lies in left kernel: ",(Mat(v)*G)%3), (Mat(v)*G)%3==0*Mat(v)*G ));
  for(k=1,#pointcls, my(v=pointcls[k]); chk(Str("point class ",v," lies in right kernel: ",((G*Mat(v)~)%3)~), (G*Mat(v)~)%3==0*G*Mat(v)~ ));
  fu=L2bnf.fu; us=List();
  for(k=1,#fu, my(u=nfbasistoalg(L2bnf,fu[k])); if(norm(u)==-1,u=-u); listput(us,u); listput(us,u^2));
  us=Vec(us);
  for(k=1,#us,
    bsu=vector(n,i,ct_lift(al[i],1,us[k])[2]);
    Gu=ct_global(A1,A3,al,bsu,Sp,0,1,1,0)[1];
    chk(Str("lift times L2-unit #",k," gives same global matrix"), Gu==G));
  for(pt=2,4, Gp=ct_global(A1,A3,al,bs0,Sp,0,1,pt,0)[1]; chk(Str("local point choice #",pt," same matrix"), Gp==G));
  for(iw=2,3, Gp=ct_global(A1,A3,al,bs0,Sp,0,iw,1,0)[1]; chk(Str("choice of prime of M (index ",iw,") same matrix"), Gp==G));
  for(k=1,#cl, my(c=cl[k]); b=ct_lift(c)[2];
    r=ct_global(A1,A3,[c],[b],Sp,al,1,1,0)[1];
    e=vector(n,i,valuation(c,al[i]));
    pred=(Mat(e)*G)%3;
    chk(Str("x=",c," row bilinear"), r==pred);
    rc=ct_global(A1,A3,al,bs0,Sp,[c],1,1,0)[1];
    predc=(G*Mat(e)~)%3;
    chk(Str("y=",c," column bilinear"), rc==predc));
  for(kx=1,3, for(ky=1,2, ct_init(A1,A3,kx,ky); ct_galois(); L2bnf=0;
    bs=vector(n,i,ct_lift(al[i])[2]); Gk=ct_global(A1,A3,al,bs,Sp,0,1,1,0)[1];
    chk(Str("T root choice kx=",kx," ky=",ky,": matrix equals base (ky=1) or its negative (ky=2, T -> -T)"), Gk==if(ky==1,G,(-G)%3))));
  ct_init(A1,A3,1,1); ct_galois(); L2bnf=0; bs=vector(n,i,ct_lift(al[i])[2]);
  for(k=1,#chk_primes, my(p=chk_primes[k]); r=ct_place(p,A1,A3,al,bs); chk(Str("p=",p," (outside S): local term is zero"), r[1]==0*r[1]));
  [G]
}
