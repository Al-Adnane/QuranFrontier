P=readstr("work/rank0_pairs.tsv");
{for(k=1,#P, my(v=eval(Str("[",strjoin(strsplit(P[k],"\t"),","),"]")),E=ellinit([v[1],0,v[2],0,0]),T=elltors(E));
  write("work/tors.tsv",v[1],"\t",v[2],"\t",v[3],"\t",v[5],"\t",T[2]));}
quit;
