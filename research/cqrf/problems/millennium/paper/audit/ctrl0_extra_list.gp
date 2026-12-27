\\ The two rank-0, torsion Z/3, Sha_an = 9 curves with N <= 6000 that the note does not list (found by ctrl0_search.gp).
{foreach(["2709b3","5859e1"], lab, my(e=ellsearch(lab), E=ellinit(e[2]), t=elltors(E), T=0);
  for(i=1,#t[2], my(o=t[2][i]); if(o%3==0 && T==0, T=ellmul(E,t[3][i],o/3)));
  print(e[1],"\t",e[2],"\t",T,"\t",#e[3],"\t",e[3],"\t",ellrootno(E),"\t",t[2]));}
quit;
