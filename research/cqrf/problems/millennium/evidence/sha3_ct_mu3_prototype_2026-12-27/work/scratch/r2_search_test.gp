read("mu3_localtools.gp");
read("r2_fields_only.gp");
pw7 = 1+3*w; pw13 = 1+4*w; pw19 = 2+5*w; pw157 = 1+13*w;
g7 = pw7/subst(pw7,w,w^2); g13 = pw13/subst(pw13,w,w^2); g19 = pw19/subst(pw19,w,w^2); g157 = pw157/subst(pw157,w,w^2);
e1m = Mod(lift(w*g157^2), polL1); e2m = Mod(lift(g7), polL1); e3m = Mod(lift(g13*g157^2), polL1); e4m = Mod(lift(g19*g157^2), polL1);
aList = [e1m,e2m,e3m,e4m];
a1c=124; a2c=0; a3c=239; a4c=-148180; a6c=-456082983;
ms0=0; ms1=124; cs0=-1908775/9; cs1=-3819701/9;
\\ test sqrt trap
print("sqrt test: ", iferr(sqrt(3 + O(7^10)), E, "NO"));
print("sqrt test2: ", iferr(sqrt(2 + O(7^10)), E, "NO"));
{findpoint(p, target, LD, N=12, K=3, tries=300)=
  my(P=0, xres, x, Delta, s, sign, y, u, v, cl, found=0, tt=0);
  for(it=1,tries,
    if(it<=30, xres = it; , xres = random(p^K));
    x = (xres % p^K) + O(p^N);
    Delta = (a1c*x + a3c)^2 + 4*(x^3 + a2c*x^2 + a4c*x + a6c);
    s = iferr(sqrt(Delta), E, 0);
    if(type(s)=="t_PADIC",
      for(sg=0,1,
        y = (-(a1c*x + a3c) + (1-2*sg)*s)/2;
        u = y + cs0 - ms0*x;
        v = cs1 - ms1*x;
        cl = ct_classL1qp(u, v, p, LD, N);
        if(cl==target, print("FOUND p=",p," it=",it," x=",x," y=",y," class=",cl); return([x,y]));
      );
    );
  );
  print("not found p=",p," target=",target);
  0
}
t=getwalltime();
LD7a = ct_localdatag(7,1);
print("targets p7: ", [ct_coordsg(aList[i],LD7a) | i<-vector(4,i,i)]);
P = findpoint(7, ct_coordsg(aList[2],LD7a)[1], LD7a);
print("time ms ", getwalltime()-t);
