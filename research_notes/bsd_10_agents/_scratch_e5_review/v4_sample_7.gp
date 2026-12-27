default(realprecision,40);
E=ellinit([-7,0,7,0,0], O(7^12));
{
for(k=0,4,
 den=7^k;
 for(a=0,48,
  x=a/den+O(7^12);
  ys=ellordinate(E,x);
  for(i=1,#ys,
   if(ys[i]!=0,
    vv=valuation(ys[i],7);
    uu=lift(ys[i]/7^vv);
    print("R\t",k,"\t",a,"\t",vv,"\t",uu);
   );
  );
 );
);
}
