\\ Step A1 (generation + rank filter) for the rank-2 control search.
\\ Spec: specs/SHA3_RANK2_DETECTION_SPEC_2026-12-27.md, section 3.1.
\\ Reads PAIRS (vector of [a1,a3]) from file INFILE, appends one TSV line per pair to OUTFILE.
\\ Columns: a1 a3 status N w rank_lo rank_hi s2 gens t ms
\\ status: nonprim | singular | N_out | w_minus | rank_lt2 | ellrank_timeout | ellrank_error | kept
\\ stack: run gp with -s 512M -D parisizemax=4G (a default() call here would abort read())
NMIN=500000; NMAX=10^8; TOUT=300;
isprim(a1,a3)={my(g=gcd(a1,a3),f,p,e); if(g==1,return(1)); f=factor(g);
  for(i=1,#f~, p=f[i,1]; if(a1%p==0 && a3%(p^3)==0, return(0))); 1};
tval(E,Ep,N)={my(P=factor(N)[,1]~, s=0, gE=ellglobalred(E), gP=ellglobalred(Ep));
  if(N%3, P=concat(P,[3]));
  for(i=1,#P, s+=valuation(elllocalred(Ep,P[i])[4],3)-valuation(elllocalred(E,P[i])[4],3));
  s + valuation(gP[2][1],3) - valuation(gE[2][1],3)};
dopair(a1,a3)={my(E,N,w,r,t0,st,Ep,t);
  if(!isprim(a1,a3), return([a1,a3,"nonprim"]));
  if(a3*(a1^3-27*a3)==0, return([a1,a3,"singular"]));
  E=ellinit([a1,0,a3,0,0]); N=ellglobalred(E)[1];
  if(N<NMIN || N>NMAX, return([a1,a3,"N_out",N]));
  w=ellrootno(E); if(w!=1, return([a1,a3,"w_minus",N,w]));
  t0=getabstime();
  r=iferr(alarm(TOUT, ellrank(E)), err, if(errname(err)=="e_ALARM", "TO", "ERR"));
  if(r=="TO", return([a1,a3,"ellrank_timeout",N,w,"","","","","",getabstime()-t0]));
  if(r=="ERR", return([a1,a3,"ellrank_error",N,w,"","","","","",getabstime()-t0]));
  st=if(r[1]>=2,"kept","rank_lt2");
  Ep=ellinit(ellisogeny(E,[0,0])[1]); t=tval(E,Ep,N);
  [a1,a3,st,N,w,r[1],r[2],r[3],if(r[1]>=2,r[4],""),t,getabstime()-t0]};
{PAIRS=read(INFILE);
 for(k=1,#PAIRS, my(v=dopair(PAIRS[k][1],PAIRS[k][2]), s=Str(v[1]));
   for(j=2,#v, s=Str(s,"\t",v[j])); write(OUTFILE,s));
 write(OUTFILE,"#DONE");}
quit;
