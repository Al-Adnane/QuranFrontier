\\ D-T1 recount: every elldata curve with N <= 2500, rank (number of generators) <= 1, 3 | #tors.
\\ Same output format as evidence/sha3_family_2026-12-27/family_list.gp.
forell(e, 1, 2500, r=#e[3]; if(r<=1, E=ellinit(e[2]); t=elltors(E); if(t[1]%3==0, T=0; for(i=1,#t[2], o=t[2][i]; if(o%3==0 && T==0, T=ellmul(E,t[3][i],o/3))); print(e[1],"\t",e[2],"\t",T,"\t",r,"\t",e[3],"\t",ellrootno(E),"\t",t[2]))));
quit;
