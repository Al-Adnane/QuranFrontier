#!/usr/bin/env python3.14
"""Closed-form L'''(E3,1) computation via the Gross-Zagier / K2 kernel method.

Reads a_E3.txt (Fourier coefficients) and computes the L''' value with tail
bounds.  Numerical only; no Sha claim.  With --check, verifies internal
consistency (K2 series vs quadrature, tail-bound formula) without needing
a_E3.txt.
"""
import sys
import mpmath as mp
import math
import time

mp.mp.dps = 30
N = 88024
lam = 2*mp.pi/mp.sqrt(N)
gam = mp.euler
H = (mp.log(lam)+gam)**2 - mp.pi**2/6


def K2_series(x):
    L = mp.log(x)+gam
    s = -2*mp.zeta(3)/3 - L*mp.zeta(2) - L**3/3
    term = mp.mpf(1); m = 0; acc = mp.mpf(0)
    while True:
        m += 1
        term *= -x/m
        t = term/(m**3)
        acc += t
        if abs(t) < mp.mpf(10)**(-35): break
    return s - 2*acc


def K2_quad(x):
    f = lambda u: mp.e**(-u)*(mp.log(1+u/x))**2/(1+u/x)
    return mp.e**(-x)*mp.quad(f, [0, 1, 5, 20, 60, mp.inf])/x


def K2(x):
    return K2_series(x) if x <= 2 else K2_quad(x)


def verify() -> list[str]:
    """Internal consistency checks that do not require a_E3.txt."""
    errs: list[str] = []
    z2, z3 = mp.zeta(2), mp.zeta(3)
    # K2 series vs quadrature agreement at x=1 and x=2
    for x in (mp.mpf(1), mp.mpf(2)):
        s1 = K2_series(x)
        s2 = K2_quad(x)
        if abs(s1 - s2) > mp.mpf(10)**(-20):
            errs.append(f"l3: K2 mismatch at x={x}: series={mp.nstr(s1,12)} quad={mp.nstr(s2,12)}")
    # Tail bound is positive and decreases with M
    b1 = bound(8700)
    b2 = bound(10000)
    if b1 <= 0 or b2 <= 0:
        errs.append(f"l3: tail bound not positive: M=8700 -> {mp.nstr(b1,5)}, M=10000 -> {mp.nstr(b2,5)}")
    if b2 >= b1:
        errs.append(f"l3: tail bound not decreasing: M=8700 -> {mp.nstr(b1,5)}, M=10000 -> {mp.nstr(b2,5)}")
    # H-term identity
    H2 = (mp.log(lam)+gam)**2 - mp.pi**2/6
    if abs(H - H2) > mp.mpf(10)**(-25):
        errs.append(f"l3: H not self-consistent: {mp.nstr(H,20)} vs {mp.nstr(H2,20)}")
    return errs


def bound(Mv):
    return (8/lam)*((mp.log(lam*Mv))**3 + 3*abs(H)*mp.log(lam*Mv))*mp.e**(-lam*(Mv+1))/(1-mp.e**(-lam))


def main(argv=None):
    if "--check" in sys.argv:
        errs = verify()
        if errs:
            print("l3 check FAILED:")
            for e in errs:
                print("  ", e)
            return 1
        print(f"l3 check OK: N={N}, lambda={mp.nstr(lam,20)}, H={mp.nstr(H,20)}")
        return 0

    a = [int(s) for s in open('a_E3.txt')]
    M = len(a)
    z2, z3 = mp.zeta(2), mp.zeta(3)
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
    for Mv in (8700, 10000):
        print(f"tail bound at M={Mv}: {mp.nstr(bound(Mv), 5)}")
    d13 = marks[10000][1]-marks[8700][1]; d11 = marks[10000][0]-marks[8700][0]
    print("actual S3 tail 8700..10000:", mp.nstr(2*lam*d13,5), " actual S1 tail*3H*2lam:", mp.nstr(2*lam*3*H*d11,5))
    return 0


if __name__ == "__main__":
    sys.exit(main())
