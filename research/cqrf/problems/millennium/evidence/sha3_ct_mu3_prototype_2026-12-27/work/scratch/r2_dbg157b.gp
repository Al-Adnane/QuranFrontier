read("mu3_localtools.gp");
read("r2_fields_only.gp");
prsM=idealprimedec(M,157); prs1=idealprimedec(L1,157);
print("prs1 count ",#prs1," prsM count ",#prsM);
for(iw=1,#prsM, W=prsM[iw]; print("W ",iw," roots: ",[r | r<- [11,14,132], nfeltval(M, th-r, W)>0]));
\\ map W to pr1
for(j=1,#prs1, my(u1=ct_unif(L1,prs1,j), im=subst(lift(u1),w,zM)); print("pr1 ",j," W over it: ",[iw | iw<-vector(#prsM,k,k), nfeltval(M,im,prsM[iw])>0]));
\\ cube test of rational reps at each W: need uniformizer of W; W.e=1 so uniformizer? ct_unif(M,prsM,iw)
for(iw=1,#prsM, W=prsM[iw]; uni=ct_unif(M,prsM,iw); bid=idealstar(M,idealpow(M,W,1),1);
 print("W",iw," val(157)=",nfeltval(M,157,W)," cubetest 1=", my(k=nfeltval(M,1,W); k%3==0 && (lg=ideallog(M,1,bid); 1)), " cubetest 157=", /* compute cube test inline below */ 0);
);
\\ implement simple cube test for global rational at W (e=1)
{ct_cube_test(elt,W,iw,prsM)= my(uni=ct_unif(M,prsM,iw), bid=idealstar(M,idealpow(M,W,1),1), k=nfeltval(M,elt,W), u, lg); if(k%3, return(0)); u=elt/uni^k; lg=ideallog(M,u,bid); for(i=1,#bid.cyc, if(bid.cyc[i]%3==0 && lg[i]%3!=0, return(0))); 1}
for(iw=1,#prsM, W=prsM[iw]; print("W",iw," cube 157: ",ct_cube_test(Mod(157,M.pol),W,iw,prsM)," cube 1: ",ct_cube_test(Mod(1,M.pol),W,iw,prsM)));
