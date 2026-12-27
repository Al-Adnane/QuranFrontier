default(parisizemax,1000000000);
E=ellinit([-7,0,7,0,0]);
Ep=ellinit([-7,0,7,245,2058]);
print("N(E5)=",ellglobalred(E)[1]," 1862=2*7^2*19:",1862==2*49*19);
for(p=2,4, if(p!=3,{},));
print("--- elllocalred E5 ---");
for(p=[2,3,7,19], print("p=",p," elllocalred=",elllocalred(E,p)));
print("--- ellap ---");
for(p=[2,3,7,19], print("p=",p," ellap=",ellap(E,p)));
print("--- brute force point counts + y-value cube checks ---");
F=function(x,y,p, return((y^2-7*x*y+7*y-x^3)%p));
for(p=[2,3,7,19],
  n=0; yset=[];
  for(x=0,p-1, for(y=0,p-1, if(F(x,y,p)==0, n++; if(y!=0, yset=concat(yset,y)))));
  print("p=",p," affine points on singular curve=",n," (smooth model #E(F_p)=affine_smooth+1)");
  ys=vecsort(yset);
  print("  distinct y-values: ",ys);
  if(p!=2,
    bad=[];
    for(i=1,#ys, y=ys[i]; if(y^((p-1)/3)%p != 1, bad=concat(bad,y)));
    print("  y-values that are NOT cubes in F_p*: ", bad, " (empty => all cubes)");
  ,
    print("  p=2: units of Z_2 are all cubes; only valuation matters"));
);
print("--- E' local data (for reference) ---");
for(p=[2,3,7,19], print("p=",p," elllocalred(E')=",elllocalred(Ep,p)," ellap(E')=",ellap(Ep,p)));
