\\ Jacobian + local solubility of cubics u1 X^3 + u2 Y^3 + u3 Z^3 = 11 XYZ
E=ellinit([11,0,630,0,0]);
Ec=ellisogenyapply; 
{myj(d,k)=ellinit([d,0,k,0,0]).j;}
print("j(E)=",E.j);
print("j(y^2+11xy+630y=x^3)==j(E): ",myj(11,630)==E.j);
print("j(y^2+11xy+9*630y=x^3)==j(E): ",myj(11,9*630)==E.j);
print("j with k=9*630 (candidate Jacobian) = ",myj(11,9*630));
F(u,x,y,z)=u[1]*x^3+u[2]*y^3+u[3]*z^3-11*x*y*z;
{grad(u,P)=[3*u[1]*P[1]^2-11*P[2]*P[3],3*u[2]*P[2]^2-11*P[1]*P[3],3*u[3]*P[3]^2-11*P[1]*P[2]];}
{sol(u,p)=for(x=0,p-1,for(y=0,p-1,for(z=0,p-1,if((x||y||z)&&F(u,x,y,z)%p==0&&vecmax(apply(t->t%p!=0,grad(u,[x,y,z]))),return([x,y,z])))));0}
{hens(u,p,P)=my(ix=0,M=p^12,t,Q=P,g);g=grad(u,P);for(i=1,3,if(g[i]%p,ix=i;break));t=P[ix];
 for(i=1,14,Q[ix]=t;g=grad(u,Q);t=(t-lift(Mod(F(u,Q[1],Q[2],Q[3]),M)/Mod(g[ix],M)))%M);
 Q[ix]=t;[F(u,Q[1],Q[2],Q[3])%M==0,Q];}
foreach([[7,1,90],[5,1,126]],u,foreach([2,3,5,7],p,my(s=sol(u,p));if(s,my(h=hens(u,p,s));print(u," p=",p," smooth point ",s," Hensel to p^12 ok=",h[1]),print(u," p=",p," no smooth F_p point"))));
quit;
