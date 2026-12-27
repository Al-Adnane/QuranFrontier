\\ For controls with dim Sel^phihat = 1: find a rational point of E with nonzero class in Q*/Q*^3
\\ under the Kummer map alpha of phihat (alpha(P) = y(P) on the Tate model; alpha(T) = 1/A3).
cubefree(q)=my(f=factor(abs(numerator(q)*denominator(q)^2)),v=[]);for(i=1,#f~,if(f[i,2]%3,v=concat(v,[[f[i,1],f[i,2]%3]])));v;
tate(a,T)=my(E0=ellinit(a),E1,E2,s,d);E1=ellchangecurve(E0,[1,T[1],0,T[2]]);s=E1.a4/E1.a3;E2=ellchangecurve(E1,[1,0,s,0]);d=denominator(E2.a1)*denominator(E2.a3);[ellchangecurve(E2,[1/d,0,0,0]),[[1,T[1],0,T[2]],[1,0,s,0],[1/d,0,0,0]]];
chk(lab,a,T,G)=my(t=tate(a,T),E3=t[1],c=t[2],A3=E3.a3,ok=cubefree(A3)!=[],out=[]);if(!ok&&#G,for(i=1,#G,my(P=ellchangepoint(ellchangepoint(ellchangepoint(G[i],c[1]),c[2]),c[3]));if(P[2]!=0&&cubefree(P[2])!=[],ok=1;out=[P[2],cubefree(P[2])])));print(lab,"\tA3=",A3,"\tA3_cubefree=",cubefree(A3),"\tgen=",out,"\tnonzero_class_found=",ok);
chk("143507c1",[0, 1, 1, 247, 337],[5, 41],[[-1, 9]]);
chk("148239e2",[0, 0, 1, 685806, -28458945],[363, 16380],[[2897, 162085]]);
chk("296478o3",[1, -1, 0, -1172920257, 18229202713053],[8587, 2960577],[[-93257/4, 45981463/8]]);
chk("341677d1",[0, 1, 1, -498493, 135301968],[408, 24],[[114, 8942]]);
chk("344043j3",[0, 0, 1, 138507450, -411712646328],[7500, 1024191],[[3182, 247459]]);
chk("344043k2",[0, 0, 1, -273810, 55147032],[300, 63],[[302, 4]]);
chk("385658j1",[1, 0, 1, -49715410, 134918439580],[4070, -1951],[[5084, 113983]]);
chk("395343g3",[0, 0, 1, 53353986, 387699586470],[588, 647514],[[2768, 746050]]);
chk("395343h2",[0, 0, 1, 161340, 22767165],[75, 5940],[[1601, 66217]]);
chk("453663j2",[0, 0, 1, -7529556, 7952472279],[1587, 189],[[1577, 499]]);
chk("468198e2",[1, -1, 0, -46305145926, 3835246746821076],[124237, -61434],[[-4449, 63572424]]);
chk("ctrl_2366d1",[1,0,1,503,-2702],[14,77],[]);
chk("ctrl_5514a2",[1,0,0,-18264,-951768],[234,2640],[]);
