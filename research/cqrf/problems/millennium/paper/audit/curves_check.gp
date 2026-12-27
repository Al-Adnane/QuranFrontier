\\ Label/model/invariant checks for every curve named in paper/sha3_family_note.tex.
\\ Run: gp -q paper/audit/curves_check.gp > paper/audit/curves_check.out
\\ Uses only PARI/GP 2.19.1 + elldata. Variable I is avoided (reserved).

badS(E) = my(f = factor(ellglobalred(E)[1])[,1]~); vecsort(setunion(Set(f), [3]));

\\ analytic Sha for rank 0 or 1 (r = rank of tabulated generators)
shaan(E, gens) = {
  my(r = #gens, L, R);
  if(r == 0, L = lfun(E, 1); R = 1,
     L = lfun(E, 1, 1); R = matdet(ellheightmatrix(E, gens)));
  L / (ellbsd(E) * R);
}

\\ E' = E/<T>, on a minimal model
quot(E, T) = ellinit(ellminimalmodel(ellinit(ellisogeny(E, T)[1])));
uscale(E, T) = my(Ep = ellinit(ellisogeny(E, T)[1]), v); ellminimalmodel(Ep, &v); v[1];

chk(lab, model, Tt, rk, S) = {
  my(e = ellsearch(lab), E = ellinit(e[2]), t = elltors(E), oT, Ss);
  oT = if(ellisoncurve(E, Tt), ellorder(E, Tt), -1);
  Ss = badS(E);
  print("CURVE\t", lab, "\tmodel_ok=", e[2] == model, "\tT_on=", ellisoncurve(E, Tt), "\tordT=", oT,
        "\trank_gens=", #e[3], "\trank_ok=", #e[3] == rk, "\tS=", Ss, "\tS_ok=", Ss == S,
        "\ttors=", t[2], "\tw=", ellrootno(E), "\tN=", ellglobalred(E)[1]);
}

print("== Table 1 and Table 3 (rank-3) curves: label -> model, T, rank, S");
chk("1862a1",  [1,0,1,-75,242], [4,1], 2, [2,3,7,19]);
chk("201042o1",[1,-1,0,-3516,81116],[37,7],3,[2,3,17,73]);
chk("308691b1",[0,0,1,306,2135],[3,55],3,[3,37,103]);
chk("216634a1",[1,0,0,-1282,36036],[4,174],3,[2,3,11,43,229]);
chk("240426e2",[1,-1,0,-199881,34443873],[271,216],3,[2,3,19,37]);
chk("250604a1",[0,1,0,-76017,8041744],[161,47],3,[2,3,31,43,47]);
chk("282286c1",[1,0,0,-107717,14239681],[114,1799],3,[2,3,29,31,157]);
chk("287014d1",[1,0,1,-37510,2793012],[114,-16],3,[2,3,7,13,19,83]);
chk("290594f1",[1,0,0,-145188,21289744],[200,412],3,[2,3,31,43,109]);
chk("307622b1",[1,0,1,-7425,1139492],[4,1051],3,[2,3,7,43,73]);
chk("310868a1",[0,1,0,-2873,58312],[33,23],3,[2,3,23,31,109]);
chk("356590d1",[1,0,1,-2708,61518],[14,155],3,[2,3,5,13,211]);
chk("413231b1",[0,1,1,-23777,1402920],[96,119],3,[3,7,13,19,239]);
chk("447764a1",[0,1,0,-11517,471871],[65,46],3,[2,3,23,31,157]);
chk("474734e1",[1,0,1,-19721,1064280],[80,-25],3,[2,3,13,19,31]);
chk("479446c1",[1,0,1,-1599316,778417170],[690,1530],3,[2,3,11,19,31,37]);
chk("490945j1",[0,1,1,-124271,16810785],[225,539],3,[3,5,7,13,83]);

print("== rank-3 named curves at p = 3 (line 82): Kodaira code (4 = IV, -4 = IV*), c3, v3(N), u");
{
foreach(["201042o1","308691b1"], lab,
  my(E = ellinit(ellsearch(lab)[2]), T = if(lab=="201042o1",[37,7],[3,55]), Ep = quot(E, T), a = elllocalred(E,3), b = elllocalred(Ep,3));
  print("P3\t", lab, "\tkodE=", a[2], "\tc3E=", a[4], "\tkodEp=", b[2], "\tc3Ep=", b[4], "\tv3N=", valuation(ellglobalred(E)[1],3), "\tu_Ep=", uscale(E,T), "\tEp_label=", ellidentify(Ep)[1][1]));
}

print("== Appendix B: 1862a1");
{
  my(ET = ellinit([-7,0,7,0,0]), E = ellinit([1,0,1,-75,242]), id = ellidentify(ET), Epm, Ep, ch, v);
  print("B\tTate model id=", id[1][1], "\tch=", id[2], "\tord(0,0)=", ellorder(ET,[0,0]));
  ch = id[2]; print("B\t(0,0) mapped to Cremona model: ", ellchangepoint([0,0], ch));
  Ep = ellisogeny(ET, [0,0]); print("B\tVelu E' coefficients=", Ep[1]);
  Epm = ellinit(Ep[1]); ellminimalmodel(Epm,&v); print("B\tE' id=", ellidentify(Epm)[1][1], "\tE' model is minimal: u=", v[1]);
  ellminimalmodel(ET,&v); print("B\tE (Tate) minimal: u=", v[1]);
  print("B\tN(E)=", ellglobalred(ET)[1], "=", factor(ellglobalred(ET)[1]), "\tN(E')=", ellglobalred(Epm)[1]);
  print("B\tTamagawa products: E ", ellglobalred(ET)[3], "  E' ", ellglobalred(Epm)[3]);
  foreach([2,3,7,19], p, my(a=elllocalred(ET,p), b=elllocalred(Epm,p)); print("B\tp=",p,"\tkodE=",a[2],"\tcE=",a[4],"\tkodEp=",b[2],"\tcEp=",b[4],"\tapE=",ellap(ET,p),"\tapEp=",ellap(Epm,p),"\tp%3=",p%3));
  print("B\tdisc(E_T) vs A3^3(A1^3-27A3): ", ET.disc, " ", 7^3*((-7)^3-27*7));
  print("B\trank gens=", #ellsearch("1862a1")[3], "\tSha_an indep check skipped (rank 2)");
}
\\ general identity disc(y^2+a1xy+a3y=x^3) = a3^3(a1^3-27a3)
{ my(e = ellinit([A1x,0,A3x,0,0])); print("B\tdisc identity: ", e.disc - A3x^3*(A1x^3-27*A3x) == 0); }

print("== Miller range: the 8 curves N<5000, and rank-2 isogeny classes N<5000");
{
  my(L = List(), cls = Map(), n2 = 0);
  forell(e, 1, 4999, my(r = #e[3]); if(r == 2,
      my(c = ellconvertname(e[1]), k = Str(c[1], c[2]));
      if(!mapisdefined(cls, k), mapput(cls, k, 1); n2++));
    if(r >= 2, my(E = ellinit(e[2]), t = elltors(E)[1]); if(t % 3 == 0, listput(L, e[1]))));
  print("MILLER\tfamily curves N<5000: ", Vec(L));
  print("MILLER\trank-2 isogeny classes (elldata, gens=2) N<5000: ", n2);
}

print("== rank-0 named controls (Table 4): model from label, Tate A3, torsion, Sha_an(E), Sha_an(E'), u_E'");
{
  my(C = [["1638j3"],["1953g3"],["4914n1"],["2366d1"],["5514a2"],["14a1"]]);
  for(k = 1, #C, my(lab = C[k][1], e = ellsearch(lab), E = ellinit(e[2]), t = elltors(E), T = 0, Ep, sE, sEp);
    for(i = 1, #t[2], my(o = t[2][i]); if(o % 3 == 0 && T == 0, T = ellmul(E, t[3][i], o/3)));
    Ep = quot(E, T); sE = shaan(E, e[3]); sEp = shaan(Ep, []);
    print("CTRL0\t", lab, "\trank=", #e[3], "\ttors=", t[2], "\tT=", T, "\tSha_an(E)=", sE, "\tSha_an(E')=", sEp,
          "\tu_Ep=", uscale(E, T), "\tEp=", ellidentify(Ep)[1][1], "\ttorsEp=", elltors(Ep)[2]));
}
{ foreach([["2366d1",[13,0,169,0,0]],["5514a2",[53,0,5514,0,0]],["1638j3",[-51,0,1,0,0]],["1953g3",[-78,0,1,0,0]],["4914n1",[27,0,1,0,0]],["14a1",[-5,0,-7,0,0]]], z,
    my(ET = ellinit(z[2])); print("TATE\t", z[1], "\tid=", ellidentify(ET)[1][1], "\tord(0,0)=", ellorder(ET,[0,0]), "\tA3=", z[2][3], "=", factor(z[2][3]), "\tA3 cube? ", ispower(z[2][3],3))); }

print("== rank-1 controls (Section 6.3): label, rank, torsion, Sha_an");
{
  my(L = ["46683w1","63973e1","79443l3","87381h3","130851g3","160398z3","164619c2","208754s1","211302bs2","262171a1","265734l1","329238n1","333333u3","426573d1","439166a1","446823g1","466830w1","143507c1","148239e2","296478o3","341677d1","344043j3","344043k2","385658j1","395343g3","395343h2","453663j2","468198e2"]);
  for(k = 1, #L, my(e = ellsearch(L[k]), E = ellinit(e[2]), t = elltors(E));
    print("CTRL1\t", L[k], "\trank=", #e[3], "\ttors=", t[2], "\tSha_an=", round(shaan(E, e[3]), &err), "\terr=", err));
}
quit;
