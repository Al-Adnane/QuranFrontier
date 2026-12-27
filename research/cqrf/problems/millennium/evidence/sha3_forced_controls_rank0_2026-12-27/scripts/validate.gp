read("scripts/oracle0.gp");
\\ named controls: 11a1 (Sha 1), 1638j3 (Sha 9, rank 0, torsion Z/3), 14a1 (Sha 1)
foreach(["11a1","14a1","1638j3","1953g3","2366d1"], c, my(E=ellsearch(c)); E=ellinit(E[2]); my(s=sha0(E)); print(c,"  L(1)=",Strprintf("%.15g",s[1]),"  ellbsd=",Strprintf("%.15g",s[2]),"  Sha_an=",Strprintf("%.12g",s[3])));
quit;
