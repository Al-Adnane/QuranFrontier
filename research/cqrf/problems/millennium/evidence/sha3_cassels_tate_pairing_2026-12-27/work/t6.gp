default(parisizemax,"3G");
nf=nfinit(w^2+w+1);
pr=idealprimedec(nf,3)[1];
u=Mod(1+3*w,w^2+w+1);
print(nffactorpadic(nf, x^3-u, pr, 20));
u2=Mod((1-w)^3,w^2+w+1);
print(nffactorpadic(nf, x^3-u2, pr, 20));
quit;
