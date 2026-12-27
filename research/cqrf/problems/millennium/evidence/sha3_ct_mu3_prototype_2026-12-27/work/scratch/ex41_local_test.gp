read("mu3_localtools.gp");
B = ellinit([0,-48,0,-1248,-8112]);
fb(x,y) = y^2 - (x^3 - 48*x^2 - 1248*x - 8112);
\\ Lift curve point mod 3^N: given x (rational/integer), y0 approximate, Newton on y
{lift_y3(x, y0, p, N)=
  my(R = x^3 - 48*x^2 - 1248*x - 8112, y = y0 + O(p^N));
  for(i=1,12, y = y - (y^2 - R)/(2*y));
  y
}
LD3 = ct_localdatag(3);
print("a1=zeta coords at 3: ", ct_coordsg(Mod(w,polL1), LD3));
print("a2=39w+52 coords at 3: ", ct_coordsg(Mod(39*w+52,polL1), LD3));
N=14;
\\ P1: x=4, y≈2+3+2*3^2 = 23
x1 = 4 + O(3^N); y1 = lift_y3(4, 23, 3, N);
print("P1 check F: ", fb(x1,y1));
u1 = y1 - 4*x1 - 52; v1 = -8*x1 - 104;
print("P1 tan_S u,v: ", u1, " ; ", v1);
print("P1 tan class: ", ct_classL1qp(u1, v1, 3, LD3, N));
\\ P2: x=3^-2, y≈3^-3 + 1 + 3^2
x2 = 1/9 + O(3^(N-4)); y2 = lift_y3(1/9, 271/27, 3, N);
print("P2 x,y: ", x2, " ; ", y2);
print("P2 check F: ", fb(x2,y2));
u2 = y2 - 4*x2 - 52; v2 = -8*x2 - 104;
print("P2 tan_S u,v: ", u2, " ; ", v2);
print("P2 tan class: ", ct_classL1qp(u2, v2, 3, LD3, N));
