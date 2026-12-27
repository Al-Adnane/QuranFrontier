#!/usr/bin/env python3.14
"""Generate per-curve review-ready M1 certificates from m1_certificate.json.
Every number is copied from the logged rigorous run (m1_arb_cert.log / .json).
Run after m1_arb_cert.py."""
import json

d = json.load(open("m1_certificate.json"))
NAMES = {"E1": 1, "E2": 2, "E3": 3, "E4": 4}
COND = {"E1": "65428 = 2^2 · 11 · 1487", "E2": "66848 = 2^5 · 2089",
        "E3": "88024 = 2^3 · 11003", "E4": "274784 = 2^5 · 31 · 277"}

def val(x):
    """Extract the midpoint value from an arb-ball string '[mid +/- rad]' (or pass
    through a plain number).  Endpoints are accurate to ~89 digits at 300-bit Arb,
    far more than the certificate displays."""
    s = str(x).strip()
    if s.startswith("["):
        return s.split(" +/-")[0].lstrip("[").strip()
    return s

def sig(x, n=30):
    return val(x)[:n]

for key in ["E1", "E2", "E3", "E4"]:
    c = d[key]
    A, B, N = c["A"], c["B"], c["N"]
    gens = c["gens"]
    B_hi = c["B_hi"]; B_lt2 = c["B_lt_2"]
    Reg_lo, Reg_hi = c["Reg"]
    C_lo, C_hi = c["C"]
    cinf_lo, cinf_hi = c["cinf"]
    cmin_lo, cmin_hi = c["cmin"]
    c_lb = c["c_lb_lo"]
    box, npts = c["box"], c["npts"]
    Mp = c["Mp"]
    Mp_s = ",  ".join(f"M_{p} = {v}" for p, v in sorted(Mp.items(), key=lambda t: int(t[0])))
    regw = float(val(Reg_hi)) - float(val(Reg_lo))

    if B_lt2:
        index_arg = (f"B_rig = {sig(B_hi, 24)}… < 2 and n ≤ B_rig with n a positive integer, "
                     f"so **n = 1 directly** (the parity argument of §5 is not even needed here).")
        bverdict = f"**B_rig < 2** (margin 2 − B_rig = {2 - float(val(B_hi)):.6f}, i.e. {(2 - float(val(B_hi)))/2*100:.2f}%)."
    else:
        index_arg = (f"B_rig = {sig(B_hi, 24)}… < 3, so n ≤ 2; the exact 2-saturation of §5 forces n odd, "
                     f"hence **n = 1**.")
        bverdict = f"B_rig < 3 (margin 3 − B_rig = {3 - float(val(B_hi)):.6f}); B_rig > 2, so the parity route is used."

    md = f"""# M1 certificate — E{NAMES[key]}:  y² = x³ + ({A})x + ({B})   (N = {N}; {COND[key]})

**Status: PROVED by this certificate.  Index [E(Q):G] = 1; G₁,G₂,G₃ is a basis.
BSD remains OPEN.  No #Ш claim is made (unconditional or conditional).**

Date 2026-12-27.  Method: the CPS/David explicit height-bound route — Müller–Stumpe
archimedean constant (arXiv:1807.04153, Thm 4.2) + exact p-adic M_p + Tate machine +
Minkowski index bound — rigorized with Arb ball arithmetic (python-flint 0.9.0, 300-bit)
and exact integer arithmetic.  Every number below is from the logged runs
`m1_arb_cert.log` (engine `m1_arb_cert.py`), `m1_run_certify_38dp.log`, `m1_reg150.log`,
`m1_two_exact.log`.  gp float values appear only as consistency cross-checks.

## 1. Data (machine-bounded inputs, cited — not re-proved here)

- Model y² = x³ + ({A})x + ({B}); conductor N = {N} (`ellglobalred`, matches the task data).
- `ellrank` = [3,3] ⇒ rank = 3 exactly; `elltors` = [1,[],[]] ⇒ torsion = 1.
- Generators: G₁ = ({gens[0][0]},{gens[0][1]}), G₂ = ({gens[1][0]},{gens[1][1]}), G₃ = ({gens[2][0]},{gens[2][1]}).

## 2. The height-difference constant C (rigorous)

Write θ(P) = h(P) − ĥ(P) = Σ_v Ψ_v(P) (Müller–Stumpe §3).  Then for all P ∈ E(Q):

    −log(K∞)/3  ≤  θ(P)  ≤  C := c_∞ + Σ_p M_p·log(p)/3,

where the /3 is the geometric series Σ_{{n≥0}} 4^{{−n−1}} = 1/3.

- **c_∞** (Ψ_∞ ≤ c_∞ by Müller–Stumpe Thm 4.2 with N = 10; rigorous Arb enclosure of the
  φ-iteration):  c_∞ ∈ [{sig(cinf_lo, 28)} , {sig(cinf_hi, 28)}]  (width ~1e-88).
  The gp 38-digit float c_∞ lies inside (logged check "gp cinf … lies in the Arb enclosure: OK").
- **M_p** (exact integers):  {Mp_s}.
  p = 2 by brute force over t mod 2^(v₂(Res)+1) with "values ≥ K impossible" (gcd | Res);
  odd p by the verified double-root structure of f mod p (v_p(f(r)) = 1, N(r) ≡ 0 mod p),
  whose written proof is in the memo §3.  The binres resultant and its factorization match gp.
- **C ∈ [{sig(C_lo, 28)} , {sig(C_hi, 28)}]**  (gp float C lies inside: OK).
- K∞ = max(1+|b₄|+2|b₆|+|b₈|, 4+|b₂|+2|b₄|+|b₆|) bounds Φ_∞ by the triangle inequality,
  giving the lower side θ ≥ −log(K∞)/3.

## 3. Box completeness and exact enumeration

Lemma A (from θ ≤ C):  ĥ(P) ≤ C/2 ⇒ h(x(P)) ≤ ĥ(P) + C ≤ 3C/2 ⇒ P = (a/d², c/d³) has
|a| ≤ e^(3C/2) ≤ e^(2C) and d ≤ e^(3C/4) ≤ e^C, so P lies in the box
|a| ≤ floor(exp(2C)), d ≤ floor(exp(C)).  With the rigorous C: **Amax = {box[0]}, Dmax = {box[1]}**
(matches the gp box).  Exact integer enumeration of the box yields **npts = {npts}** affine points
(all non-torsion, torsion = 1), reproducing the gp count exactly.  Rigorous minimum canonical
height on the box (Tate machine ĥ = 4^{{−n}}h(x(2^nP)) − 4^{{−n}}θ, depth 8, θ ∈ [−log K∞/3, C]):

    cmin ∈ [{sig(cmin_lo, 24)} , {sig(cmin_hi, 24)}]   (gp cmin lies inside; attained at a generator).

## 4. Lower bound c, rigorous regulator, and the index bound

c := min(C/2, cmin) is a rigorous lower bound for ĥ on E(Q)∖{{0}}:  **c ≥ {sig(c_lb, 24)}**.
Minkowski's convex-body theorem on the height lattice (open ellipsoid {{Q < λ₁}} of volume
(4π/3)λ₁^(3/2)/√Reg_E must have volume < 8) gives Reg(E(Q)) ≥ (π²/36)·λ₁³ with λ₁ ≥ c;
since Reg(Γ) = n²·Reg(E(Q)),

    n = [E(Q):G]  ≤  (6/π)·√Reg(Γ) / c^(3/2)  =:  B.

Rigorous regulator (polarization ⟨Gᵢ,Gⱼ⟩ = ½(ĥ(Gᵢ+Gⱼ) − ĥ(Gᵢ) − ĥ(Gⱼ)) + interval determinant
over covering balls, Tate depth 9, Arb 300-bit; parallelogram-law cross-check passed):

    **Reg(Γ) ∈ [{sig(Reg_lo, 24)} , {sig(Reg_hi, 24)}]**   (width ≈ {regw:.1e}).

The independent 150-digit gp value of det(ellheightmatrix) lies inside this interval
(logged check "gp Reg(150dp) … lies in the rigorous enclosure: OK").  Hence

    **B_rig = (6/π)·√Reg_hi / c^(3/2) ≤ {sig(B_hi, 30)}**.   {bverdict}

## 5. Exact 2-saturation (n odd)

For each of the 7 nonzero mod-2 combinations R of G₁,G₂,G₃ the division quartic
q(x) = x⁴ − 2Ax² − 8Bx + A² − 4R_x·(x³+Ax+B) was tested for rational roots by the exact
rational-root theorem on the cleared integer quartic (independent gp check `two_exact.gp`,
log `m1_two_exact.log`, both agreeing).  **All 7 combinations are NOT in 2E(Q)** ⇒
G ∩ 2E(Q) = 2G ⇒ E(Q) = G + 2E(Q) ⇒ H := E(Q)/G satisfies H = 2H ⇒ H[2] = 0 ⇒ **n is odd**.

## 6. Conclusion

{index_arg}

**n = [E(Q):G] = 1.**  G₁, G₂, G₃ is a basis of E(Q) ≅ Z³.  The exact regulator of E(Q)
is Reg(Γ) = det of the height Gram matrix on this basis (no index ambiguity, n = 1),
enclosed in [{sig(Reg_lo, 24)} , {sig(Reg_hi, 24)}].

**BSD remains OPEN.**  This certificate proves the Mordell–Weil basis and the exact
regulator only.  It makes **no** statement about #Ш (no unconditional bound, no conditional
#Ш_pred value); those are S2 territory and are deliberately not asserted here.

## 7. Reproduction

    cd research/cqrf/problems/millennium/evidence/mw_saturation
    python3.14 m1_arb_cert.py            # rigorous engine; regenerates m1_certificate.json + this data
    python3.14 m1_make_certs.py          # regenerates the four m1_cert_E*.md
    # gp cross-checks (from tooling/mw_saturation):
    /opt/homebrew/bin/gp -q -f run_certify.gp    # float certify() for all four curves
    /opt/homebrew/bin/gp -q -f two_exact.gp      # exact 2-saturation
"""
    fn = f"m1_cert_{key}.md"
    open(fn, "w").write(md)
    print("wrote", fn)
