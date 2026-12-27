default(parisizemax,"3G");
read("ct_setup.gp");
ct_init(11,630,1,1); print("r2_11_630: cubic L2 = ",cx," disc(cx)=",factor(poldisc(cx))); 
bn=bnfinit(subst(cx*pollead(cx)^2,x,x/pollead(cx))/1,1); 
print("L2 monic: ",polredbest(subst(cx*3^2,x,x/3)/3)); print("M = ",M.pol, " disc ", factor(M.disc));
quit;
