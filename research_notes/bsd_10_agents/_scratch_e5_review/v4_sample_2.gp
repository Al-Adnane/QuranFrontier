default(realprecision,40);
E=ellinit([-7,0,7,0,0], O(2^12));
{
for(k=0,4,
 den=2^k;
 for(a=0,15,
  x=a/den+O(2^12);
  ys=ellordinate(E,x);
  for(i=1,#ys,
   if(ys[i]!=0,
    vv=valuation(ys[i],2);
    uu=lift(ys[i]/2^vv);
    print("R\t",k,"\t",a,"\t",vv,"\t",uu);
   );
  );
 );
);
}
