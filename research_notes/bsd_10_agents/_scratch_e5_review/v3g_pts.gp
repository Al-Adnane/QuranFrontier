default(parisizemax,1000000000);
P=[2,3,7,19];
E=ellinit([-7,0,7,0,0]);
print("== affine points on singular reduction ==");
{
for(ii=1,4,
 p=P[ii];
 n=0;
 for(x=0,p-1,
  for(y=0,p-1,
   if((y^2-7*x*y+7*y-x^3)%p==0,
    n=n+1;
   );
  );
 );
 print("p=",p," affine pts=",n," ellap=",ellap(E,p)," p+1-a_p=",p+1-ellap(E,p));
);
}
print("== non-cube y-values among affine points with y!=0 ==");
{
for(ii=3,4,
 p=P[ii];
 bad=[];
 for(x=0,p-1,
  for(y=1,p-1,
   if((y^2-7*x*y+7*y-x^3)%p==0,
    if(y^((p-1)/3)%p!=1,
     bad=concat(bad,[x,y]);
    );
   );
  );
 );
 print("p=",p," non-cube-y points: ",bad);
);
}
