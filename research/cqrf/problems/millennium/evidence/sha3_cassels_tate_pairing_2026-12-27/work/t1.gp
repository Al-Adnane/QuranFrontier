read("ct_setup.gp");
ct_init(2,30);
print(M.disc," ",M.sign);
print("zM=",zM," xT=",xT);
print("yT=",yT);
print("on curve:", subst(subst(y^2+A1*x*y+A3*y-x^3,x,xT),y,yT) );
quit;
