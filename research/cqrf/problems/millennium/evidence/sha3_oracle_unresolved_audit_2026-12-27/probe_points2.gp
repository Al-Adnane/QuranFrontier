{
  my(E=ellinit([30,0,1367,0,0]), v, Em, P=[12,1], Pm, HV=[10000,30000,100000,300000,1000000], stop=0);
  Em=ellminimalmodel(E,&v);
  Pm=ellchangepoint(P,v);
  for(k=1,#HV,
    if(!stop,
      my(H=HV[k], t=getabstime(), pts=ellratpoints(E,H), new=0);
      for(i=1,#pts,
        my(Q=pts[i]);
        if(!(Q==[0,0] || Q==[0,-1367] || Q==P || Q==[12,-1728]),
          my(Qm=ellchangepoint(Q,v));
          my(d=abs(matdet(ellheightmatrix(Em,[Pm,Qm]))));
          print("H=",H," point=",Q," det=",d);
          if(d>10^-5, new++)
        )
      );
      print("H=",H," npts=",#pts," ms=",getabstime()-t," new_indep=",new);
      if(new>0, stop=1)
    )
  );
}
print("done");
quit;
