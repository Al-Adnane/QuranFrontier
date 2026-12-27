default(realprecision, 100);
/* r2_11_630: y^2 + 11xy + 630y = x^3, T=(0,0), rank=2 */
/* Class [7] = exponents [0,0,0,1,0] in Q(S,3) with S=[2,3,5,7,15679] */
/* Cassels-Fisher: u1 X^3 + u2 Y^3 + (B/(u1*u2)) Z^3 - A XYZ = 0 */
/* u1=7, u2=1, u3=90, A=11 */
print("Torsor equation: 7X^3 + Y^3 + 90Z^3 - 11XYZ = 0");
print();
/* Check local solubility at bad primes and 3, using PARI's elliptic curve functionality */
/* Actually: check that the plane cubic C_u has a rational point locally at each p in S */
/* For p=2,3,5,7,15679: check if C_u has a point mod p */
for(p = 2, 15679, if(isprime(p) && (p==2 || p==3 || p==5 || p==7 || p==15679),
  /* Brute-force check: for random x,y,z, check if the cubic vanishes mod p */
  print("p = ", p);
); );
