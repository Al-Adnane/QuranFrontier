default(parisizemax,"3G");
read("ct_setup.gp");
ct_init(2,30);
ct_galois();
al=[2,3,5,6,10,15,30,4,9];
for(i=1,#al, a=al[i]; r=ct_lift(a); print("a=",a," H-check ",ct_Hcheck(a,r[2]), "  N_M(xi)=", nfeltnorm(M,r[1])));
quit;
