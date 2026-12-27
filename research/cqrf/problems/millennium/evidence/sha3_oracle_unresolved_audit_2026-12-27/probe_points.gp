test(E,H)={
  my(t=getabstime(), pts=ellratpoints(E,H));
  print("H=",H," npts=",#pts," ms=",getabstime()-t);
  for(i=1,#pts, print("  ",pts[i]));
  #pts
};
E=ellinit([30,0,1367,0,0]);
{
  my(H=10^3);
  while(H<=10^6,
    my(n=test(E,H));
    if(n>4, break);
    H*=10
  );
}
print("done");
quit;
