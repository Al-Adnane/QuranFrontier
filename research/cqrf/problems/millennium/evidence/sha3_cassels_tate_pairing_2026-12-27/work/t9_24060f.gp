default(parisizemax,"3G");
read("ct_setup.gp");
A1=2;A3=30; Sp=[2,3,5,401]; al=[2,3,5];
paperG=[0,1,2;2,0,1;1,2,0];
paper2=[1,0,0;0,0,0;0,0,0]; paper3=[2,1,1;2,0,1;1,2,2]; paper5=[0,0,1;0,0,0;0,0,1];
sgn(M1,M2)={my(r=0); if((M1-M2)%3==0*M1, r=1); if((M1+M2)%3==0*M1, r=r+2); r};
chk(name,cond)=print(if(cond,"PASS ","FAIL "),name);
run(kx,ky,iw,pt,mults,tag)={
  my(bs=vector(3,i,ct_lift(al[i],1,mults[i])[2]));
  my(r=ct_global(A1,A3,al,bs,Sp,0,iw,pt,0));
  print("[",tag,"] GLOBAL ",r[1]);
  r
};
ct_init(A1,A3,1,1); ct_galois();
print("L2 poly ",cx, "  M disc ",M.disc);
r=run(1,1,1,1,[1,1,1],"base");
G=r[1];
chk("global matrix = +paper or -paper (mod 3)", G==paperG%3 || G==(-paperG)%3);
s= if(G==paperG%3,1,-1); print("sign relative to paper: ",s);
loc=r[2]; 
for(k=1,#loc, p=loc[k][1]; if(p==2, chk("local p=2 equals sign*paper", loc[k][2]==(s*paper2)%3)); if(p==3, chk("local p=3 equals sign*paper", loc[k][2]==(s*paper3)%3)); if(p==5, chk("local p=5 equals sign*paper", loc[k][2]==(s*paper5)%3)); if(p==401, chk("local p=401 trivial", loc[k][2]==0*loc[k][2])));
chk("alternating (diag 0, antisym)", G[1,1]==0&&G[2,2]==0&&G[3,3]==0&&(G+G~)%3==0*G);
print("rank over F_3 of global matrix: ", matrank(G*Mod(1,3)));
\\ independence of P and of prime w
for(pt=1,4, r2=run(1,1,1,pt,[1,1,1],concat("pt",Str(pt))); chk(Str("P choice ",pt), r2[1]==G));
for(iw=1,3, r2=run(1,1,iw,1,[1,1,1],concat("iw",Str(iw))); chk(Str("prime-of-M choice ",iw), r2[1]==G));
quit;
