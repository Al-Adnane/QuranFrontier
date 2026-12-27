E = ellinit([124,0,239,0,0]);
r = ellisogeny(E, [0,0]);
Ep = ellinit(r[1]);
print("r[1] = ", r[1]);
print("r[2] = ", r[2]);
\\ try kernel polynomial for dual
for(k=1,3,
  if(k==1, K = 3*x+15376);
  if(k==2, K = x + 15376/3);
  if(k==3, K = [x + 15376/3, y - (3*x^2+124*x+239)/(2*y+124*x+239)] );
  print("try k=",k);
  trap(, print("err ", E2), s = ellisogeny(Ep, K); print("ok: ", s[1][1..5]));
);
\\ compute x(S), y(S) in Q(zeta3)
xS = -15376/3;
f = y^2 + (124*xS+239)*y - xS^3;
print("yS poly: ", f);
print("roots: ", nfroots(nfinit(x^2+x+1), subst(f,y,y)));
