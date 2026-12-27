default(realprecision,40);
E=ellinit([-7,0,7,0,0], O(3^12));
{
for(k=0,4,
 den=3^k;
 for(a=0,26,
  x=a/den+O(3^12);
  ys=ellordinate(E,x);
  for(i=1,#ys,
   if(ys[i]!=0,
    vv=valuation(ys[i],3);
    uu=lift(ys[i]/3^vv);
    print("R\t",k,"\t",a,"\t",vv,"\t",uu);
   );
  );
 );
);
}
