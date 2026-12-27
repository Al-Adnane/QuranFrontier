\\ Set C: 300 random Cremona-range curves (conductor 11..499999) with a rational point of order 3. PARI used as a data source only.
default(parisizemax,2G);
setrand(202612210);
want=100; got=0; seen=Map();
{
while(got<want,
  N=11+random(499989);
  L=ellsearch(N);
  if(#L==0, next);
  c=L[random(#L)+1];
  if(mapisdefined(seen,c[1]), next);
  E=ellinit(c[2]);
  t=elltors(E);
  if(t[1]%3, next);
  \\ find a point of order 3
  P=0;
  for(i=1,#t[3], g=t[3][i]; n=ellorder(E,g); if(n%3==0, P=ellmul(E,g,n/3); break));
  if(P==0, next);
  r=ellrank(E);
  if(r[1]!=r[2], next);
  mapput(seen,c[1],1);
  gens=r[4];
  print(c[1],"\t",c[2],"\t",P,"\t",r[1],"\t",gens);
  got++
)}
quit;
