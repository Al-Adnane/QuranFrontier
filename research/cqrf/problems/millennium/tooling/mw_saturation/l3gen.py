import mpmath as mp, math, time
mp.mp.dps = 30
import sys
N = int(sys.argv[2])
lam = 2*mp.pi/mp.sqrt(N)
gam = mp.euler
H = (mp.log(lam)+gam)**2 - mp.pi**2/6
print("lambda =", mp.nstr(lam, 20), " H =", mp.nstr(H, 20))

a = [int(s) for s in open(sys.argv[1])]
M = len(a)
z2, z3 = mp.zeta(2), mp.zeta(3)
def K2_series(x):
    L = mp.log(x)+gam
    s = -2*z3/3 - L*z2 - L**3/3
    # -2 * sum_{m>=1} (-1)^m x^m/(m^3 m!)
    term = mp.mpf(1); m = 0; acc = mp.mpf(0)
    while True:
        m += 1
        term *= -x/m            # (-1)^m x^m / m!
        t = term/(m**3)
        acc += t
        if abs(t) < mp.mpf(10)**(-35): break
    return s - 2*acc
def K2_quad(x):
    f = lambda u: mp.e**(-u)*(mp.log(1+u/x))**2/(1+u/x)
    return mp.e**(-x)*mp.quad(f, [0, 1, 5, 20, 60, mp.inf])/x
def K2(x):
    return K2_series(x) if x <= 2 else K2_quad(x)
# sanity: series vs quadrature at x=2 and x=1
print("K2 check x=2: ", mp.nstr(K2_series(2),20), mp.nstr(K2_quad(2),20))
print("K2 check x=1: ", mp.nstr(K2_series(1),20), mp.nstr(K2_quad(1),20))

t0 = time.time()
S1 = mp.mpf(0); S3 = mp.mpf(0)
marks = {8700: None, 10000: None}
E1 = mp.expint
for n in range(1, M+1):
    x = lam*n
    an = a[n-1]
    if an == 0:
        if n in marks: marks[n] = (S1, S3)
        continue
    S1 += an*E1(1, x)/x
    S3 += an*3*K2(x)/x
    if n in marks: marks[n] = (S1, S3)
print("time", round(time.time()-t0,1), "s")
for m_, (s1, s3) in marks.items():
    print(f"M={m_}: S1={mp.nstr(s1,12)}  S3={mp.nstr(s3,20)}")
S1f, S3f = marks[10000]
L3 = 2*lam*(S3f + 3*H*S1f)
print("L'''(E3,1) closed form  =", mp.nstr(L3, 25))
print("H-term contribution 2*lam*3*H*S1 =", mp.nstr(2*lam*3*H*S1f, 10))
print("without H-term: 2*lam*S3 =", mp.nstr(2*lam*S3f, 25))
# tail bound formula
def bound(Mv):
    return (8/lam)*((mp.log(lam*Mv))**3 + 3*abs(H)*mp.log(lam*Mv))*mp.e**(-lam*(Mv+1))/(1-mp.e**(-lam))
for Mv in (8700, 10000):
    print(f"tail bound at M={Mv}: {mp.nstr(bound(Mv), 5)}")
d13 = marks[10000][1]-marks[8700][1]; d11 = marks[10000][0]-marks[8700][0]
print("actual S3 tail 8700..10000:", mp.nstr(2*lam*d13,5), " actual S1 tail*3H*2lam:", mp.nstr(2*lam*3*H*d11,5))
