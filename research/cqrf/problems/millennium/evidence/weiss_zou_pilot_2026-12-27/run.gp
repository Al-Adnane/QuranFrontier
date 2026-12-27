
{for(t=-10000,10000,
  E=ellinit([0,0,0,t,1]);
  N=ellglobalred(E)[1];
  w=ellrootno(E);
  to=elltors(E)[1];
  r=ellrank(E);
  write("/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/weiss_zou_pilot_2026-12-27/e_t_raw.tsv", Str(t,"\t",N,"\t",w,"\t",to,"\t",r[1],"\t",r[2],"\t",r[3],"\t",-16*(4*t^3+27)));
);}
quit;
