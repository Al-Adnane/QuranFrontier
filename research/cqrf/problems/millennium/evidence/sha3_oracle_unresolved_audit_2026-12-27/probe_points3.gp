run(H)={
  my(E=ellinit([30,0,1367,0,0]), t=getabstime(), pts=ellratpoints(E,H));
  print("H=",H," npts=",#pts," ms=",getabstime()-t);
  for(i=1,#pts, print("  ",pts[i]));
};
run(10^7);
run(10^8);
quit;
