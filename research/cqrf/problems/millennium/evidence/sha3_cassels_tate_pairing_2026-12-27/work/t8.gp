default(parisizemax,"3G");
read("ct_setup.gp");
A1=2;A3=30;
ct_init(A1,A3); ct_galois();
Sp=[2,3,5,401];
al=[2,3,5];
bs=vector(3,i,ct_lift(al[i])[2]);
r=ct_global(A1,A3,al,bs,Sp);
print("GLOBAL ",r[1]," extra primes ",r[3]);
\\ extra check primes

quit;
