#!/usr/bin/env python3
"""General Weierstrass group law over Q (Fractions), for the 201042o1 saturation question.
E: y^2 + a1 x y + a3 y = x^3 + a2 x^2 + a4 x + a6.
Formulas derived from the chord-tangent construction; verified against gp elladd/ellmul.
"""
from fractions import Fraction as F

class E:
    def __init__(self, a1, a2, a3, a4, a6):
        self.a1, self.a2, self.a3, self.a4, self.a6 = map(F, (a1, a2, a3, a4, a6))
    def neg(self, P):
        if P is None: return None
        x, y = P
        return (x, -y - self.a1*x - self.a3)
    def add(self, P, Q):
        if P is None: return Q
        if Q is None: return P
        x1, y1 = P; x2, y2 = Q
        if x1 == x2:
            # P == -Q  -> O ;  P == Q -> double
            if y1 == -y2 - self.a1*x1 - self.a3:
                return None
            lam = (3*x1*x1 + 2*self.a2*x1 + self.a4 - self.a1*y1) / (2*y1 + self.a1*x1 + self.a3)
        else:
            lam = (y2 - y1) / (x2 - x1)
        mu = y1 - lam*x1
        x3 = lam*lam + self.a1*lam - self.a2 - x1 - x2
        y3 = -(lam + self.a1)*x3 - mu - self.a3
        return (x3, y3)
    def mul(self, k, P):
        if P is None or k == 0: return None
        if k < 0: return self.mul(-k, self.neg(P))
        R = None; Q = P
        while k:
            if k & 1: R = self.add(R, Q)
            Q = self.add(Q, Q); k >>= 1
        return R

def key(P):
    return "O" if P is None else (str(P[0]), str(P[1]))

if __name__ == "__main__":
    import subprocess, json, sys
    a = [1, -1, 0, -3516, 81116]
    ec = E(*a)
    v1 = (F(34), F(-14)); v2 = (F(31), F(19)); v3 = (F(35), F(-21)); w3 = (F(25), F(-104))
    # verify against gp on a few ops
    tests = []
    for (P, Q, name) in [(v1, v2, "v1+v2"), (v1, v3, "v1+v3"), (v2, v3, "v2+v3"),
                          (v1, v1, "2v1"), (w3, w3, "2w3"), (v1, w3, "v1+w3")]:
        R = ec.add(P, Q)
        tests.append((name, [str(x) for x in P], [str(x) for x in Q],
                      None if R is None else [str(x) for x in R]))
    script = "default(parisizemax,1000000000);\nE=ellinit([%s]);\n" % ",".join(map(str, a))
    for name, P, Q, R in tests:
        script += "print(\"%s\\t\", elladd(E,[%s],[%s]));\n" % (name, ",".join(P), ",".join(Q))
    open("/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/t1_sensitivity/gl_check.gp", "w").write(script)
    out = subprocess.run(["/opt/homebrew/bin/gp", "-s", "1000000000", "-q",
                          "/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/t1_sensitivity/gl_check.gp"],
                         capture_output=True, text=True, timeout=120).stdout
    gp = {}
    for line in out.splitlines():
        if "\t" in line:
            k, v = line.split("\t", 1); gp[k] = v.strip()
    ok = True
    for name, P, Q, R in tests:
        g = gp.get(name)
        # gp prints [x, y] or [0] for infinity
        if R is None:
            match = g == "[0]"
        else:
            match = g == "[%s, %s]" % (R[0], R[1])
        print(name, "py=", R, "gp=", g, "MATCH" if match else "MISMATCH")
        ok = ok and match
    print("GROUP_LAW_VERIFIED" if ok else "GROUP_LAW_BROKEN")