\\ Prime-by-prime audit of 1862a1 and its 3-isogenous curve (Tate model y^2 - 7xy + 7y = x^3, T = (0,0)).
E=ellinit([-7,0,7,0,0]); iso=ellisogeny(E,[0,0]); Ep=ellinit(iso[1]);
print("label E\t",ellidentify(E)[1][1],"\tlabel Ep\t",ellidentify(ellminimalmodel(Ep))[1][1]);
print("Ep model\t",Ep[1..5]); print("N\t",ellglobalred(E)[1]," ",ellglobalred(Ep)[1],"\tu\t",ellglobalred(E)[2][1]," ",ellglobalred(Ep)[2][1]);
foreach([2,3,7,19],p, a=elllocalred(E,p); b=elllocalred(Ep,p); print(p,"\tkodE ",a[2],"\tcE ",a[4],"\tkodEp ",b[2],"\tcEp ",b[4],"\tap ",ellap(E,p)));
print("tamagawa products\t",ellglobalred(E)[3]," ",ellglobalred(Ep)[3]);
