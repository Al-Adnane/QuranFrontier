read("scripts/oracle0.gp");
P=readstr(INFILE);
{for(k=1,#P, my(v=eval(Str("[",strjoin(strsplit(P[k],"\t"),","),"]")),a1=v[1],a3=v[2],t0=getabstime(),r,s);
  r=iferr(alarm(900,one(a1,a3)),e,if(errname(e)=="e_ALARM","TO",Str("ERR:",errname(e))));
  if(type(r)=="t_STR", write(OUTFILE,a1,"\t",a3,"\t",if(r=="TO","timeout",r)),
    s=Str(a1,"\t",a3,"\tok"); for(j=1,#r, s=Str(s,"\t",if(type(r[j])=="t_REAL",Strprintf("%.30g",r[j]),r[j]))); write(OUTFILE,s,"\t",getabstime()-t0)));
write(OUTFILE,"#DONE");}
quit;
