default(parisizemax,"3G");
read("ct_setup.gp");
A1=11;A3=630; Sp=[2,3,5,7,15679]; al=[2,3,5,7];
chk(name,cond)=print(if(cond,"PASS ","FAIL "),name);
ct_init(A1,A3,1,1); ct_galois();
print("cubic ",cx," M disc ",factor(M.disc));
{
bs=vector(4,i,ct_lift(al[i])[2]);
for(i=1,4, print("a=",al[i]," Hcheck ",ct_Hcheck(al[i],bs[i])));
r=ct_global(A1,A3,al,bs,Sp,0,1,1,1);
print("GLOBAL (rows x=2,3,5,7; cols y=2,3,5,7):"); print(r[1]); print("extra primes ",r[3]);
}
quit;
