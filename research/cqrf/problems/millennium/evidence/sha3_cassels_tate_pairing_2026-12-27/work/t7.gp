default(parisizemax,"3G");
read("ct_setup.gp");
A1=2;A3=30;
ct_init(A1,A3); ct_galois();
al=[2,3,5];
bs=vector(3,i,ct_lift(al[i])[2]);
for(i=1,3,print("a=",al[i]," val facts at primes (b):"));
tot=matrix(3,3);



ps=[2,3,5,401];
for(k=1,#ps, p=ps[k]; r=ct_place(p,A1,A3,al,bs); print("p=",p," local matrix ",r[1]," info ",r[2]," deg",r[3]); tot+=r[1]);
print("global ", tot%3);
quit;
