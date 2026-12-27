p=15679; print("15679 prime: ",isprime(p)," mod 3 = ",p%3, " factor N: ",factor(3292590));
F(u,x,y,z)=u[1]*x^3+u[2]*y^3+u[3]*z^3-11*x*y*z;
grad(u,P)=[3*u[1]*P[1]^2-11*P[2]*P[3],3*u[2]*P[2]^2-11*P[1]*P[3],3*u[3]*P[3]^2-11*P[1]*P[2]];
{foreach([[7,1,90],[5,1,126]],u,my(found=0);
 for(y=0,p-1, my(r=polrootsmod(Mod(u[3],p)*z^3-Mod(11*y,p)*z+Mod(u[2]*y^3+u[1],p),p)); 
   for(i=1,#r, my(P=[1,y,lift(r[i])],g=grad(u,P)); if(vecmax(apply(t->t%p!=0,g)), found=P; break)); if(found,break));
 print(u," p=15679 smooth F_p point: ",found," F check: ",F(u,found[1],found[2],found[3])%p));}
\\ discriminant primes of the cubic via Jacobian-type: use resultant-free check: discriminant of E'
Ep=ellinit([1,0,0,-31490,-3203730]); print("disc(E') factor: ",factor(Ep.disc));
quit;
