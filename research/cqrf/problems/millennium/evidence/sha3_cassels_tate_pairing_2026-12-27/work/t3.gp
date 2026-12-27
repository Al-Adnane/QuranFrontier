default(parisizemax,"3G");
read("ct_setup.gp");
A1=2;A3=-2;
ct_init(A1,A3);
ct_galois();
print("cubic: ",cx);
Eq=ellinit([A1,0,A3,0,0]);
P=[1,1]; print(ellisoncurve(Eq,P));
Q=ellmul(Eq,P,2); print(Q);
foreach([P,Q,elladd(Eq,P,Q)], R, print("point ",R," y=",R[2]); print(ct_Hcheck(R[2], ct_tanT(R,A1,A3))));
\\ homomorphism
tP=ct_tanT(P,A1,A3); tQ=ct_tanT(Q,A1,A3); tPQ=ct_tanT(elladd(Eq,P,Q),A1,A3);
print("hom: ", ct_iscubeM(tPQ/(tP*tQ)));
quit;
