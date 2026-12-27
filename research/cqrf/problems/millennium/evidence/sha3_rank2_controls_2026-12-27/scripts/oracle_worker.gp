\\ Step A3 (oracle, spec section 3.3): analytic Sha of E and E' = E/<T> for rank-2 curves.
\\ BSD-CONDITIONAL: Sha_an is the value BSD predicts for #Sha; it is not a proof of anything about Sha.
\\ Run with: gp -q -s 512M -D parisizemax=4G; INFILE holds a vector of [label,[a1,a3],gens].
\\ One output line per curve (TSV): label a1 a3 status N w Lpp/2 R c shaE Rp cp shaEp tors torsp nG nGp torsStruct satGensEmin satGensEpmin satB ms
\\ status: ok | timeout | error | lpp_zero
SATB=1000; TOUT=600;
oracle1(a1,a3,gens)={my(E,Em,v,G,R,c,iso,Ep,Epm,vp,Gp,Rp,cp,L,lpp,N);
  E=ellinit([a1,0,a3,0,0]); Em=ellminimalmodel(E,&v); N=ellglobalred(E)[1];
  G=ellchangepoint(gens,v); G=ellsaturation(Em,G,SATB);
  R=matdet(ellheightmatrix(Em,G)); c=ellbsd(Em);
  iso=ellisogeny(E,[0,0]); Ep=ellinit(iso[1]);
  Gp=vector(#gens,i,ellisogenyapply(iso[2],gens[i]));
  Epm=ellminimalmodel(Ep,&vp); Gp=ellchangepoint(Gp,vp);
  Gp=select(P->P!=[0], Gp); Gp=ellsaturation(Epm,Gp,SATB);
  Rp=matdet(ellheightmatrix(Epm,Gp)); cp=ellbsd(Epm);
  L=lfuncreate(Em); lpp=lfun(L,1,2)/2;
  [N,ellrootno(Em),lpp,R,c,lpp/(R*c),Rp,cp,lpp/(Rp*cp),elltors(Em)[1],elltors(Epm)[1],#G,#Gp,Str(elltors(Em)[2]),Str(G),Str(Gp)]};
{default(realprecision,57); PAIRS=read(INFILE);
 for(k=1,#PAIRS, my(lab=PAIRS[k][1], a1=PAIRS[k][2][1], a3=PAIRS[k][2][2], g=PAIRS[k][3], t0=getabstime(), r, s);
   r=iferr(alarm(TOUT, oracle1(a1,a3,g)), err, if(errname(err)=="e_ALARM","TO",Str("ERR:",errname(err))));
   if(type(r)=="t_STR", s=Str(lab,"\t",a1,"\t",a3,"\t",if(r=="TO","timeout",r)),
     s=Str(lab,"\t",a1,"\t",a3,"\t",if(abs(r[3])<10^-30,"lpp_zero","ok"));
     for(j=1,#r, s=Str(s,"\t",if(type(r[j])=="t_REAL", Strprintf("%.45g",r[j]), r[j]))));
   s=Str(s,"\t",SATB,"\t",getabstime()-t0); write(OUTFILE,s));
 write(OUTFILE,"#DONE");}
quit;
