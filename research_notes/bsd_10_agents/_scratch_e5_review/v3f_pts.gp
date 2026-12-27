default(parisizemax,1000000000);
E=ellinit([-7,0,7,0,0]);
print("== affine points on singular reduction ==");
for(p=[2,3,7,19], { n=0; for(x=0,p-1, { for(y=0,p-1, { if((y^2-7*x*y+7*y-x^3)%p==0, { n++; }); }); }); print("p=",p," affine pts=",n," ellap=",ellap(E,p)," #E(F_p)=p+1-a_p=",p+1-ellap(E,p)); });
print("== non-cube y-values among affine points with y!=0 ==");
for(p=[7,19], { bad=[]; for(x=0,p-1, { for(y=1,p-1, { if((y^2-7*x*y+7*y-x^3)%p==0, { if(y^((p-1)/3)%p!=1, { bad=concat(bad,[x,y]); }); }); }); }); print("p=",p," non-cube-y points: ",bad); });
