default(parisizemax,"3G");
read("ct_setup.gp");
chkc(A1,A3,Sp,al,tag)={
 ct_init(A1,A3,1,1); ct_galois(); L2bnf=0;
 my(bs=vector(#al,i,ct_lift(al[i])[2]), r=ct_global(A1,A3,al,bs,Sp,0,1,1,0), nd=0, mult=[]);
 for(k=1,#r[2], my(inf=r[2][k][3]); for(m=1,#inf, if(type(inf[m][1])=="t_STR", nd++, mult=concat(mult,[[inf[m][1],inf[m][3]]]))));
 print(tag," disagreeing-xi-solution events: ",nd,"   (prime, #xi solutions) per class: ",mult);
}
chkc(2,30,[2,3,5,401],[2,3,5],"24060f");
chkc(11,630,[2,3,5,7,15679],[2,3,5,7],"r2_11_630");
quit;
