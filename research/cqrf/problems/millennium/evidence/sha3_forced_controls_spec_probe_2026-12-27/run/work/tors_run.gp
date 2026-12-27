V=read("/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_forced_controls_spec_probe_2026-12-27/run/work/tors_in.gp"); for(k=1,#V, write("/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_forced_controls_spec_probe_2026-12-27/run/work/tors.tsv", Str(V[k][1],"\t",elltors(ellinit([V[k][2],0,V[k][3],0,0]))[2])));
quit;
