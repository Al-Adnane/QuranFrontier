/* Probe ellrank behavior on small curves with rational 3-torsion */
{
  my(n=0);
  for(N=11,1000,
    my(v=ellsearch(N));
    for(i=1,#v,
      my(E=ellinit(v[i][2]));
      if(elltors(E)[1]==3,
        my(r=ellrank(E));
        if(r[1]>=2 && #r[4]<r[1],
          print(v[i][1]," tors=",elltors(E)[1]," ellrank=",r);
          n++;
          if(n>=20, break)
        )
      )
    );
    if(n>=20, break)
  );
  print("found=",n);
}
quit;
