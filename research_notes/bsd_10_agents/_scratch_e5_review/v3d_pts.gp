default(parisizemax,1000000000);
Ff=function((x,y,p), (y^2-7*x*y+7*y-x^3)%p);
print("== affine points on singular reduction, y-values, cube check ==");
for(p=[2,3,7,19], print("p=",p," ellap=",ellap(ellinit([-7,0,7,0,0]),p)));
for(p=[2,3,7,19], n=0; for(x=0,p-1, for(y=0,p-1, if(Ff([x,y,p])==0, n++))); print("p=",p," affine pts on singular curve=",n));
for(p=[7,19], bad=[]; for(x=0,p-1, for(y=1,p-1, if(Ff([x,y,p])==0, if(y^((p-1)/3)%p!=1, bad=concat(bad,[x,y]))))); print("p=",p," affine pts with y!=0 that are NOT cubes in F_p*: ",bad," (empty=>all y-values of nonzero-y points are cubes)"));
print("p=19 node check: F(3,7)=",Ff([3,7,19])," grad: fx=",( -7*7-3*9)%19," fy=",(2*7-7*3+7)%19);
print("p=2 singular: F(1,1)=",Ff([1,1,2])," grad: fx=",( -7*1-3*1)%2," fy=",(2*1-7*1+7)%2);
print("7 is a cube in F_19*:", 7^6%19==1, " 7^2=",7^2%19);
