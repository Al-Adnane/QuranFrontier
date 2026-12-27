\\ Dedupe helper (spec 3.1): j-invariant and minimal model of each certified curve.
\\ INFILE: vector of [label,a1,a3]; OUTFILE: label j minimal-a-invariants
{V=read(INFILE); for(k=1,#V, my(E=ellinit([V[k][2],0,V[k][3],0,0]), Em=ellminimalmodel(E));
  write(OUTFILE, Str(V[k][1],"\t",E.j,"\t",Em[1..5])));}
quit;
