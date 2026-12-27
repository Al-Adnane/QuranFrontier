default(parisizemax,"3G");
read("ct_setup.gp");
A1=2;A3=30; Sp=[2,3,5,401]; al=[2,3,5];
chk(name,cond)=print(if(cond,"PASS ","FAIL "),name);
ct_init(A1,A3,1,1); ct_galois();
bs0=vector(3,i,ct_lift(al[i])[2]);
G=ct_global(A1,A3,al,bs0,Sp,0,1,1,0)[1];
print("base ",G);
fu=L2bnf.fu; print("#fundamental units of L2: ",#fu);
{
us=List(); for(k=1,#fu, u=nfbasistoalg(L2bnf,fu[k]); if(norm(u)==-1,u=-u); listput(us,u); listput(us,u^2); listput(us,u^-1));
us=Vec(us);
for(k=1,#us,
  bsu=vector(3,i,ct_lift(al[i],1,us[k])[2]);
  Gu=ct_global(A1,A3,al,bsu,Sp,0,1,1,0)[1];
  chk(Str("lift times unit #",k," (norm ",norm(us[k]),") global ",Gu," H-check ",ct_Hcheck(al[1],bsu[1])), Gu==G));
}
cl=[6,10,15,30,4,9,12,18,20,36,45,50];
{
for(k=1,#cl, c=cl[k]; b=ct_lift(c)[2];
  r=ct_global(A1,A3,[c],[b],Sp,al,1,1,0)[1];
  e=[valuation(c,2),valuation(c,3),valuation(c,5)];
  pred=(Mat(e)*G)%3;
  chk(Str("x=",c," row ",r," bilinear prediction ",pred), r==pred);
  rc=ct_global(A1,A3,al,bs0,Sp,[c],1,1,0)[1];
  predc=(G*Mat(e)~)%3;
  chk(Str("y=",c," column ",rc~," prediction ",predc~), rc==predc));
}
{
for(kx=1,3, for(ky=1,2, ct_init(A1,A3,kx,ky); ct_galois(); L2bnf=0;
  bs=vector(3,i,ct_lift(al[i])[2]); Gk=ct_global(A1,A3,al,bs,Sp,0,1,1,0)[1];
  chk(Str("T root choice kx=",kx," ky=",ky," -> ",Gk), Gk==G)));
}
quit;
