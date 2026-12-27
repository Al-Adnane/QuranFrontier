// Naive search for primitive integer points (X,s,t), |X|,|s|,|t|<=H on an integral ternary cubic
// G = sum c[i][j][k] X^i s^j t^k.  For each (X,s) solve the cubic in t numerically (long double),
// test integers near each real root EXACTLY with __int128. Usage: ptsearch H c300 c210 c201 c120 c111 c102 c030 c021 c012 c003
// monomial order: X^3, X^2 s, X^2 t, X s^2, X s t, X t^2, s^3, s^2 t, s t^2, t^3
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
typedef __int128 I; typedef long double LD;
static long long gcdll(long long a,long long b){ if(a<0)a=-a; if(b<0)b=-b; while(b){long long t=a%b;a=b;b=t;} return a;}
int main(int argc,char**argv){
  long long H=atoll(argv[1]); long long c[10]; for(int i=0;i<10;i++) c[i]=atoll(argv[2+i]);
  long long found=0;
  for(long long X=0;X<=H;X++){
    for(long long s=-H;s<=H;s++){
      if(X==0 && s<0) continue;
      // f(t)=D t^3 + Cq t^2 + Bq t + A0
      I D=c[9]; I Cq=(I)c[5]*X+(I)c[8]*s; I Bq=(I)c[2]*X*X*0; // placeholder reset below
      // t^2 coefficient: c[5] X t^2 + c[8] s t^2 ; t^1: c[2] X^2 + c[4] X s + c[7] s^2 ; t^0: c[0] X^3 + c[1] X^2 s + c[3] X s^2 + c[6] s^3
      Bq=(I)c[2]*X*X+(I)c[4]*X*s+(I)c[7]*(I)s*s;
      I A0=(I)c[0]*X*X*X+(I)c[1]*(I)X*X*s+(I)c[3]*(I)X*s*s+(I)c[6]*(I)s*s*s;
      // real roots of D t^3+Cq t^2+Bq t+A0 (D!=0 here)
      LD d=(LD)D,b=(LD)Cq,cc=(LD)Bq,a0=(LD)A0;
      LD roots[3]; int nr=0;
      // normalise
      LD p=cc/d-(b/d)*(b/d)/3.0L, q=2.0L*powl(b/d,3)/27.0L-(b/d)*(cc/d)/3.0L+a0/d, sh=-(b/d)/3.0L;
      LD disc=q*q/4.0L+p*p*p/27.0L;
      if(disc>0){ LD sq=sqrtl(disc); LD u=cbrtl(-q/2.0L+sq), v=cbrtl(-q/2.0L-sq); roots[nr++]=u+v+sh; }
      else { LD r=sqrtl(-p*p*p/27.0L); if(r==0){roots[nr++]=sh;} else { LD ph=acosl(fmaxl(-1.0L,fminl(1.0L,-q/(2.0L*r)))); LD m=2.0L*cbrtl(r);
          for(int k=0;k<3;k++) roots[nr++]=m*cosl((ph+2.0L*M_PI*k)/3.0L)+sh; } }
      for(int r=0;r<nr;r++){
        long long t0=(long long)llroundl(roots[r]);
        for(long long t=t0-2;t<=t0+2;t++){
          if(t>H||t<-H) continue;
          I val=((D*t+Cq)*t+Bq)*t+A0;
          if(val==0){
            long long g=gcdll(gcdll(X,s),t); if(g==1){ printf("POINT %lld %lld %lld\n",X,s,t); found++; }
          }
        }
      }
    }
  }
  // degenerate D==0 not expected (t^3 coeff nonzero)
  printf("DONE H=%lld found=%lld\n",H,found);
  return 0;
}
