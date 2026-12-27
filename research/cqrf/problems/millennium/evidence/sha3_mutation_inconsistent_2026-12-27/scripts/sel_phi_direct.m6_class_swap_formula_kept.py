#!/usr/bin/env python3.14
"""Direct computation of Sel^phi(E/Q) for phi : E -> E' = E/<T>, T a rational 3-torsion point,
WITHOUT Cassels' ratio. Written independently of tooling/sha3_isogeny_descent.py (agent E, 2026-12-27).

Method.
  ker phi = <T> = Z/3 (trivial action). Over K = Q(w), w^2+w+1 = 0, Z/3 = mu_3, so
  H^1(K, E[phi]) = K*/K*^3, and H^1(Q, Z/3) = H^1(K, Z/3)^Gal = the MINUS part of K*/K*^3
  (classes a with sigma(a) = a^-1 mod cubes), because sigma inverts mu_3 and [K:Q] = 2 is prime to 3.
  Kummer map of phi: alpha'(P) = y - y0 - lam*(x - x0) on E', where T' = (x0, y0) generates
  ker(phihat) = mu_3 (x0 in Q, y0 in K \\ Q) and lam is the tangent slope at the flex T'.
  This is the function with divisor 3(T') - 3(O) that becomes "y" on the form y^2+b1xy+b3y = x^3.
  Global space: minus part of K(S,3), S = {3} u bad primes; basis w and pi_p/conj(pi_p) for p = 1 mod 3.
  Local condition at p in S: test at ONE prime pr | p; the local image is the span of alpha'(P) for
  sampled P in E'(Q_p) (the Galois-invariant part of the K_pr image equals the image of E'(Q_p)).
  Completeness of the sampled image, with no Tamagawa numbers: the phihat image (y on the Tate model
  of E, sampled on E(Q_p)) and the phi image are exact annihilators under local Tate duality, so
  dim W_phi + dim W_phihat = dim H^1(Q_p, Z/3) (2 if p = 3 or p = 1 mod 3, else 1). Both spans
  are lower bounds; if they sum to that dimension, both are exact. Otherwise the curve is INCOMPLETE.
  Sel^phihat is also rebuilt here (classes in Q(S,3)), so the excess is recomputed without Cassels.

Usage: python3.14 sel_phi_direct.py IN.tsv OUT.jsonl   (IN rows: label, a-invariants, T, rank, gens)
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
from fractions import Fraction as F

GP = "/opt/homebrew/bin/gp"


def gp(script: str) -> list[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script + "\nquit;\n")
    r = subprocess.run([GP, "-q", "-s", "2000000000", f.name], capture_output=True, text=True,
                       timeout=3600)
    if r.returncode or "***" in r.stderr:
        raise RuntimeError(r.stderr[-1500:])
    return r.stdout.splitlines()


# ---------------- exact arithmetic in K = Q(w) : pairs (a, b) = a + b w ----------------

def kmul(x, y):
    a, b = x; c, d = y           # w^2 = -1 - w
    return (a * c - b * d, a * d + b * c - b * d)


def kconj(x):
    a, b = x                     # sigma(w) = w^2 = -1 - w
    return (a - b, -b)


def knorm(x):
    a, b = x
    return a * a - a * b + b * b


def kinv(x):
    n = knorm(x); c = kconj(x)
    return (F(c[0]) / n, F(c[1]) / n)


def kadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def ksc(q, x):
    return (q * x[0], q * x[1])


def vp(n: int, p: int) -> int:
    if n == 0:
        return 10 ** 9
    v = 0
    while n % p == 0:
        n //= p; v += 1
    return v


def vq(q: F, p: int) -> int:
    return vp(q.numerator, p) - vp(q.denominator, p)


# ---------------- residue / local class maps ----------------

def sqrt_mod_p_root(p: int) -> int:
    """a root of z^2+z+1 mod p (p = 1 mod 3)."""
    for g in range(2, p):
        z = pow(g, (p - 1) // 3, p)
        if z != 1:
            return z
    raise ValueError(p)


def hensel_zeta(p: int, z: int, N: int) -> int:
    m = p
    for _ in range(N.bit_length() + 2):
        m = min(m * m, p ** N)
        f = (z * z + z + 1) % m
        z = (z - f * pow(2 * z + 1, -1, m)) % m
    return z % p ** N


class Place:
    """One prime pr of K above p; class map K_pr* -> F_3^h for elements given as rational pairs."""

    def __init__(self, p: int, PREC: int = 60):
        self.p = p
        self.N = PREC
        if p == 3:
            self.kind, self.h = "ram", 4
            self.pi = (F(1), F(-1))                     # 1 - w
            # U1/U4 coordinates: U4 = 1 + 9 O; enumerate Z/9[w] units = 1 mod pi
            def mul9(x, y):
                a, b = x; c, d = y
                return ((a * c - b * d) % 9, (a * d + b * c - b * d) % 9)
            pi = (1, 8)                                 # 1 - w mod 9
            pi2 = mul9(pi, pi); pi3 = mul9(pi2, pi)
            gens = [((1 + pi[0]) % 9, pi[1]), ((1 + pi2[0]) % 9, pi2[1]), ((1 + pi3[0]) % 9, pi3[1])]
            table = {}
            pw = lambda x, e: (lambda r: r)(self._pow9(x, e, mul9))
            for i in range(3):
                for j in range(3):
                    for k in range(3):
                        e = mul9(mul9(pw(gens[0], i), pw(gens[1], j)), pw(gens[2], k))
                        table[e] = (i, j, k)
            assert len(table) == 27, "U1/U4 basis not independent"
            self.table = table
        elif p % 3 == 1:
            self.kind, self.h = "split", 2
            z = sqrt_mod_p_root(p)
            self.zeta = hensel_zeta(p, z, self.N)
            self.mod = p ** self.N
            # residue cube-root-of-unity reference: image of w
            self.w_res = self.zeta % p
        else:
            self.kind, self.h = "inert", 2
            self.mod = p ** self.N

    @staticmethod
    def _pow9(x, e, mul):
        r = (1, 0)
        for _ in range(e):
            r = mul(r, x)
        return r

    # valuation and unit part of an exact (rational-pair) element, at this place
    def val_unit(self, x):
        p = self.p
        a, b = F(x[0]), F(x[1])
        if a == 0 and b == 0:
            raise ZeroDivisionError
        den = a.denominator * b.denominator
        A, B = int(a * den), int(b * den)        # x = (A + B w)/den
        vden = vp(den, p)
        if self.kind == "inert":
            v = min(vp(A, p) if A else 10 ** 9, vp(B, p) if B else 10 ** 9)
            A //= p ** v; B //= p ** v
            dd = den // p ** vden
            return v - vden, (A, B, dd)
        if self.kind == "ram":
            v = vp(A * A - A * B + B * B, 3)
            z = (A, B)
            for _ in range(v):                   # z/pi = z * conj(pi) / 3, conj(pi) = 2 + w
                z = kmul(z, (2, 1))
                assert z[0] % 3 == 0 and z[1] % 3 == 0
                z = (z[0] // 3, z[1] // 3)
            for _ in range(vden):                # 1/3 = pi^-2 * (-w)
                z = kmul(z, (0, -1))
            dd = den // 3 ** vden
            return v - 2 * vden, (z[0], z[1], dd)
        # split: embed w -> zeta in Z_p
        m = self.mod
        t = (A + B * self.zeta) % m
        v = vp(t, p) if t else None
        if v is None or v > self.N - 8:
            raise ValueError("precision")
        dd = den // p ** vden
        return v - vden, ((t // p ** v), 0, dd)

    def cls(self, x):
        p = self.p
        v, (A, B, dd) = self.val_unit(x)
        if self.kind == "split":
            u = A * pow(dd, -1, p) % p
            t = pow(u, (p - 1) // 3, p)
            ref = [1, self.w_res, self.w_res * self.w_res % p]
            return (v % 3, ref.index(t))
        if self.kind == "inert":
            inv = pow(dd, -1, p)
            u = (A * inv % p, B * inv % p)
            e = (p * p - 1) // 3
            t = self._fpow(u, e)
            ref = [(1, 0), (0, 1), (p - 1, p - 1)]   # 1, w, w^2 = -1 - w
            return (v % 3, ref.index(t))
        # ramified p = 3: v_pi, then unit mod 9 in U1/U4 after sign
        inv = pow(dd, -1, 9)
        u = (A * inv % 9, B * inv % 9)
        if (u[0] + u[1]) % 3 == 2:                   # residue -1: multiply by -1 (a cube)
            u = ((-u[0]) % 9, (-u[1]) % 9)
        assert (u[0] + u[1]) % 3 == 1
        return (v % 3,) + self.table[u]

    def _fpow(self, u, e):
        p = self.p
        def mul(x, y):
            a, b = x; c, d = y
            return ((a * c - b * d) % p, (a * d + b * c - b * d) % p)
        r, base = (1, 0), u
        while e:
            if e & 1:
                r = mul(r, base)
            base = mul(base, base); e >>= 1
        return r



def qclass(p: int, q: F) -> tuple:
    """class of a rational q in Q_p*/Q_p*^3 (independent rewrite)."""
    v = vq(q, p)
    u = q / F(p) ** v
    if p == 3:
        r = u.numerator * pow(u.denominator, -1, 9) % 9
        if r % 3 == 2:
            r = (-r) % 9
        return (v % 3, {1: 0, 4: 1, 7: 2}[r])        # U1/U1^3 = <4> mod 9
    if p % 3 == 2:
        return (v % 3,)
    r = u.numerator * pow(u.denominator, -1, p) % p
    z = sqrt_mod_p_root(p)
    t = pow(r, (p - 1) // 3, p)
    return (v % 3, [1, z, z * z % p].index(t))


# ---------------- F_3 linear algebra ----------------

def rref(rows, n):
    rows = [list(r) for r in rows]
    piv, R = [], []
    for col in range(n):
        k = next((i for i, r in enumerate(rows) if r[col] % 3), None)
        if k is None:
            continue
        r = rows.pop(k)
        inv = 1 if r[col] % 3 == 1 else 2
        r = [(x * inv) % 3 for x in r]
        rows = [[(x - y * row[col]) % 3 for x, y in zip(row, r)] for row in rows]
        R = [[(x - y * row[col]) % 3 for x, y in zip(row, r)] for row in R]
        R.append(r); piv.append(col)
    return R, piv


def rank(rows, n):
    return len(rref(rows, n)[0]) if rows else 0


def nullity_of_conditions(cond_rows, n):
    """dimension of {e in F_3^n : M e = 0}."""
    return n - rank(cond_rows, n)


def annihilator(span_rows, h):
    """basis of {f in F_3^h : f . s = 0 for all s in span}."""
    R, piv = rref(span_rows, h) if span_rows else ([], [])
    free = [c for c in range(h) if c not in piv]
    out = []
    for fc in free:
        v = [0] * h
        v[fc] = 1
        for r, pc in zip(R, piv):
            v[pc] = (-r[fc]) % 3
        out.append(v)
    # out spans the kernel of the matrix R (vectors x with R x = 0), i.e. span^perp
    return out


# ---------------- per-curve GP data ----------------

def gp_data(a, T, gens, S_extra=()):
    s = f"""
E0=ellinit({a}); T={T}; G={gens};
\\\\ own Tate model: T -> (0,0), horizontal flex tangent
c1=[1,T[1],0,T[2]]; E1=ellchangecurve(E0,c1); G1=ellchangepoint(G,c1);
c2=[1,0,E1.a4/E1.a3,0]; E2=ellchangecurve(E1,c2); G2=ellchangepoint(G1,c2);
d=denominator(E2.a1)*denominator(E2.a3); c3=[1/d,0,0,0]; E=ellchangecurve(E2,c3); G3=ellchangepoint(G2,c3);
if(E.a2!=0||E.a4!=0||E.a6!=0, error("not Tate form"));
ET=[E.a1,0,E.a3,0,0]; E=ellinit(ET); print("ET\\t",ET);
iso=ellisogeny(E,[0,0]); Ep=ellinit(iso[1]); print("EP\\t",iso[1]);
PG=vector(#G3,i,ellisogenyapply(iso[2],G3[i])); print("GE\\t",G3); print("GEP\\t",PG);
N=ellglobalred(E)[1]; S=Set(concat(factor(N)[,1]~,[3])); print("N\\t",N); print("S\\t",S);
f=elldivpol(Ep,3); fa=factor(f); X0=[];
{{for(i=1,#fa[,1], if(poldegree(fa[i,1])==1, x0=-polcoeff(fa[i,1],0)/polcoeff(fa[i,1],1);
  B=Ep.a1*x0+Ep.a3; C=x0^3+Ep.a2*x0^2+Ep.a4*x0+Ep.a6; D=B^2+4*C;
  if(D<0 && issquare(D/(-3)), X0=concat(X0,[[x0,B,D]]))))}};
print("X0\\t",X0);
"""
    out = {}
    for ln in gp(s):
        if "\t" in ln:
            k, v = ln.split("\t", 1)
            out[k.strip()] = v.strip()
    return out


def sample_script(model, p, N):
    """points of the curve over Q_p: prints x (exact) and y as valuation, abs precision, lift."""
    maxa = 63 if p == 2 else (242 if p == 3 else min(p ** 3 - 1, 300))
    L = [f"E=ellinit({model});", f"pr(x)=my(ys=ellordinate(E,x+O({p}^{N})));"
         f"for(i=1,#ys, if(ys[i]!=0, print(\"P\\t\",x,\"\\t\",valuation(ys[i],{p}),\"\\t\",padicprec(ys[i],{p}),\"\\t\",lift(ys[i]/{p}^valuation(ys[i],{p})))));"]
    L.append("{")
    for k in range(5):
        L.append(f"for(a=-{maxa},{maxa}, pr(a/{p}^{2*k}));")
    for j in (1, 2, 3):
        L.append(f"for(a=-{min(maxa, 80)},{min(maxa, 80)}, pr(a*{p}^{j}));")
    # near singular points of the reduction (p > 3): roots of disc of the cubic mod p
    if p > 3:
        L.append(f"Fx=4*x^3+E.b2*x^2+2*E.b4*x+E.b6; g=gcd(Mod(1,{p})*Fx, Mod(1,{p})*deriv(Fx));"
                 f"if(poldegree(g)>=1, rr=polrootsmod(g,{p}); for(i=1,#rr, xs=lift(rr[i]);"
                 f" for(j=0,4, for(a=-40,40, pr(xs+a*{p}^j)))));")
    L.append("}")
    pts = []
    for ln in gp("\n".join(L)):
        if ln.startswith("P\t"):
            _, x, v, pr_, u = ln.split("\t")
            pts.append((F(x), int(v), int(pr_), int(u)))
    return pts


def parse_vec(s):
    return json.loads(s.replace("~", ""))


def run_curve(label, a, T, r, gens):
    t0 = time.time()
    d = gp_data(a, T, gens)
    ET = [F(t) for t in d["ET"].strip("[]").split(",")]
    EP = [F(t) for t in d["EP"].strip("[]").split(",")]
    ETs = "[" + ",".join(str(t) for t in ET) + "]"; EPs = "[" + ",".join(str(t) for t in EP) + "]"
    S = parse_vec(d["S"])
    x0s = d["X0"].strip("[]").split(",")
    assert len(x0s) == 3, ("expected exactly one mu_3 subgroup", d["X0"])
    x0, Bq, Dq = (F(t.strip(" []")) for t in x0s)
    s2 = Dq / F(-3)
    from math import isqrt
    sq = F(isqrt(s2.numerator), isqrt(s2.denominator)); assert sq * sq == s2
    # sqrt(-3) = 1 + 2w ; y0 = (-B + sq*sqrt(-3))/2
    y0 = (F(-Bq) / 2 + sq / 2, sq)
    a1, a2, a3, a4, a6 = (F(t) for t in EP)
    # check T' on E' : y0^2 + (a1 x0 + a3) y0 - (x0^3 + a2 x0^2 + a4 x0 + a6) = 0
    lhs = kadd(kadd(kmul(y0, y0), ksc(a1 * x0 + a3, y0)), (-(x0 ** 3 + a2 * x0 ** 2 + a4 * x0 + a6), F(0)))
    assert lhs == (0, 0), lhs
    num = kadd((3 * x0 ** 2 + 2 * a2 * x0 + a4, F(0)), ksc(-a1, y0))
    den = kadd(ksc(F(2), y0), (a1 * x0 + a3, F(0)))
    lam = kmul(num, kinv(den))

    def alpha(x, y):     # x rational, y rational
        return kadd(kadd((F(y), F(0)), ksc(F(-1), y0)), ksc(-(F(x) - x0), lam))

    # check T' is a flex of E' (tangent meets with multiplicity 3): x-coordinates of tangent
    # intersection: x^3 + (a2 - lam^2 - a1 lam) x^2 + ... = (x - x0)^3 ; coefficient of x^2:
    c2 = kadd((a2, F(0)), ksc(F(-1), kadd(kmul(lam, lam), ksc(a1, lam))))
    assert c2 == (-3 * x0, F(0)), ("T' not a flex", c2)

    gE = _parse_points(d["GE"]); gEP = _parse_points(d["GEP"])
    rec = {"label": label, "S": S, "x0": str(x0), "y0": [str(y0[0]), str(y0[1])],
           "lam": [str(lam[0]), str(lam[1])], "local": {}}
    # ----- global basis of the minus part of K(S,3): w, pi/conj(pi) for split p
    basis = [("w", (F(0), F(1)))]
    for p in S:
        if p % 3 == 1:
            pi = _prime_element(p)
            basis.append((f"pi{p}/conj", kmul(pi, kinv(kconj(pi)))))
    # sanity: every basis element is in the minus part: x * sigma(x) is a cube (= 1 here)
    for nmz, x in basis:
        assert kmul(x, kconj(x)) == (1, 0), nmz
    nphi = len(basis)
    cond_phi = []
    # ----- Q(S,3) basis for Sel^phihat
    qbasis = [F(p) for p in S]
    cond_hat = []
    # global points: alpha' of phi(gens) and must be minus-type: alpha * sigma(alpha) a cube
    glob_checks = []
    for (x, y) in gEP:
        al = alpha(x, y)
        if al != (0, 0):
            glob_checks.append(_is_cube_K(kmul(al, kconj(al))))
    rec["global_alpha_norms_are_cubes"] = all(glob_checks) if glob_checks else None
    complete = True
    for p in S:
        pl = Place(p)
        Nprec = 40 if p < 100 else 16
        # phi side — M1 SWAP: now samples E(Q_p) on the Tate model ET and uses the
        # phihat-side y-class map (qclass), i.e. phihat's computation in the phi branch
        hq = 1 if p % 3 == 2 else 2
        ptsP = sample_script(ETs, p, Nprec)
        cl_phi, used = set(), 0
        for (x, v, prc, u) in ptsP:
            if v + 4 > prc:
                continue
            cl_phi.add(qclass(p, F(u) * F(p) ** v)); used += 1
        for (x, y) in gE:
            if y != 0:
                cl_phi.add(qclass(p, F(y)))
        span_phi = rref([list(c) for c in cl_phi], hq)[0]
        dphi = len(span_phi)
        # phihat side — M1 SWAP: now samples E'(Q_p) on the Velu model EP and uses
        # the phi-side Kummer map (alpha') in the phihat branch
        ptsE = sample_script(EPs, p, Nprec)
        cl_hat = set()
        for (x, v, prc, u) in ptsE:
            y = F(u) * F(p) ** v
            al = alpha(x, y)
            if al == (0, 0):
                continue
            try:
                vv, _ = pl.val_unit(al)
            except ValueError:
                continue
            e = 2 if pl.kind == "ram" else 1
            if vv + 6 > e * prc:          # too close to the precision of y: discard
                continue
            cl_hat.add(pl.cls(al))
        for (x, y) in gEP:
            al = alpha(x, y)
            if al != (0, 0):
                cl_hat.add(pl.cls(al))
        # p = 1 mod 3: T' itself is in E'(Q_p); alpha'(T') = alpha'(-T')^-1, compute via -T'
        if pl.kind == "split":
            ym = kadd(ksc(F(-1), y0), (-(a1 * x0 + a3), F(0)))      # y(-T') in K
            alm = kadd(kadd(ym, ksc(F(-1), y0)), ksc(F(0), lam))      # x = x0
            c = pl.cls(alm)
            cl_hat.add(c); cl_hat.add(tuple((-t) % 3 for t in c))
        span_hat = rref([list(c) for c in cl_hat], pl.h)[0]
        dhat = len(span_hat)
        ok = (dphi + dhat == hq)
        complete &= ok
        # minus-part check of sampled phi classes: inert p -> valuation 0 mod 3
        minus_ok = all(c[0] == 0 for c in cl_hat) if pl.kind == "inert" else None
        rec["local"][str(p)] = {"place": pl.kind, "dim_W_phi": dphi, "dim_W_phihat": dhat,
                                "dim_H1_Qp": hq, "duality_sum_ok": ok, "phi_points_used": used,
                                "inert_minus_ok": minus_ok}
        # conditions (M1 SWAP): annihilator of the y-class span applied to the
        # Q(S,3) (phihat) basis, and annihilator of the minus-part span applied
        # to the minus-part (phi) basis — global bases swapped with the sides
        ann = annihilator(span_phi, hq)
        qcls = [qclass(p, q) for q in qbasis]
        for f in ann:
            cond_phi.append([sum(fi * ci for fi, ci in zip(f, bc)) % 3 for bc in qcls])
        annh = annihilator(span_hat, pl.h)
        bcls = [pl.cls(x) for _, x in basis]
        for f in annh:
            cond_hat.append([sum(fi * ci for fi, ci in zip(f, bc)) % 3 for bc in bcls])
    dim_phi = nullity_of_conditions(cond_phi, nphi)          # M6: baseline phi formula (nphi variables)
    dim_hat = nullity_of_conditions(cond_hat, len(qbasis))  # M6: baseline phihat formula (|S| variables)
    rec.update({"dim_minus_K_S3": nphi, "dim_sel_phi_direct": dim_phi,
                "dim_sel_phihat_direct": dim_hat, "rank": r,
                "excess_direct": dim_phi + dim_hat - (r + 1), "complete": complete,
                "seconds": round(time.time() - t0, 2)})
    return rec


def _parse_points(s):
    s = s.strip()
    if s in ("[]", ""):
        return []
    inner = s[1:-1]
    pts, depth, cur = [], 0, ""
    for ch in inner:
        if ch == "[":
            depth += 1
            if depth == 1:
                cur = ""; continue
        if ch == "]":
            depth -= 1
            if depth == 0:
                xs = [t.strip() for t in cur.split(",")]
                if len(xs) == 2:
                    pts.append((F(xs[0]), F(xs[1])))
                continue
        if depth >= 1:
            cur += ch
    return pts


_pe = {}


def _prime_element(p):
    if p in _pe:
        return _pe[p]
    from math import isqrt
    # a^2 - a b + b^2 = p
    for b in range(1, isqrt(4 * p // 3) + 2):
        disc = 4 * p - 3 * b * b
        if disc < 0:
            break
        s = isqrt(disc)
        if s * s == disc and (b + s) % 2 == 0:
            a = (b + s) // 2
            _pe[p] = (F(a), F(b)); return _pe[p]
    raise ValueError(p)


def _is_cube_K(x):
    a, b = x
    out = gp(f"nf=nfinit(y^2+y+1); print(#nfroots(nf, x^3-Mod(({a})+({b})*y, y^2+y+1))>0);")
    return out[-1].strip() == "1"


def main():
    inp, outp = sys.argv[1:3]
    with open(outp, "w") as fo:
        for ln in open(inp):
            if not ln.strip():
                continue
            parts = ln.rstrip("\n").split("\t")
            lab, a, T, r, gens = parts[0], json.loads(parts[1]), json.loads(parts[2]), int(parts[3]), parts[4]
            try:
                rec = run_curve(lab, a, T, r, gens)
            except Exception as ex:
                import traceback
                rec = {"label": lab, "error": f"{type(ex).__name__}: {ex}",
                       "trace": traceback.format_exc()[-1500:]}
            fo.write(json.dumps(rec, sort_keys=True) + "\n"); fo.flush()
            print(lab, rec.get("dim_sel_phi_direct"), rec.get("dim_sel_phihat_direct"),
                  rec.get("excess_direct"), rec.get("complete"), rec.get("error", ""), flush=True)


if __name__ == "__main__":
    main()
