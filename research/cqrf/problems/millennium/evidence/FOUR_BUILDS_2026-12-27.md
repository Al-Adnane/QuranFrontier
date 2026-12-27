# Four next-step builds — results and honest boundaries (2026-12-27)

Status: internal, machine-bounded; BSD remains OPEN. Only 3-torsion claims; no
Sha finiteness, `#Sha`, BSD, or `Sha[3^∞]` claims.

## 1. F2 tame local Tate pairing at p=7,19 — BUILT and verified

Using the direct-script local coordinates `(v mod 3, unit class)` and the tame cubic
Hilbert pairing matrix
\[
M=\begin{pmatrix}0&1\\-1&0\end{pmatrix},
\qquad (a,b)\mapsto v_a t_b - t_a v_b\pmod 3,
\]
the E5 local spans were checked:

| prime | span W_phi | span W_phihat | orthogonal | W_phihat = annihilator(W_phi) | dim sum = H¹ |
|---:|---|---|---|---|---|
| 7 | `(1,0)` | `(1,0)` | true | true | true |
| 19 | full F3² | 0 | true | true | true |

Output: `e5_f2_tame_pairing_2026-12-27.json`.

**Still open:** p=2 inert (phi-space dimension 2 vs dual 1; basis conversion needed)
and p=3 ramified (wild Hilbert symbol on the principal-unit filtration). F2 is therefore
closed at the tame split primes, not yet fully closed.

## 2. E5 exact 2-saturation — BUILT; full index-1 proof still blocked

E5 minimal model `[1,0,1,-75,242]` maps to short model
`y² = x³ - (3577/48)x + 214669/864`; scaling `X=36x, Y=216y` gives the integral short
model `Y² = X³ - 96579 X + 11592126` with generators `(-357,756)`, `(-105,4536)`.

Exact rational-root tests on the division quartic show all three nonzero mod-2 free
combinations are **not in 2E(Q)**. Therefore the free Mordell–Weil index is **odd**
(exact 2-saturation verified). Output: `e5_saturation_2026-12-27/e5_exact_2sat.json`.

**Still open:** full index-1 certificate. The CPS/Arb height bound for the scaled E5
short model has not been computed; the scaled model has high p-adic resultants
(`binres = 2^28·3^24·7^8·19^2`), so the simple 2-adic brute-force `M_2` and odd-prime
`M_p` scripts from E1–E4 do not directly apply. The old M1 exact 2-saturation + Arb
certificates remain a separate E1–E4 result, not an E5 index-1 proof.

## 3. Explicit torsor conversion — attempted; blocked on a genuine 3-covering map

Available: explicit Selmer/cohomology class representatives for the 10 rank-2 excess-2
controls (8 in Q(S,3) for `Sha(E')[phihat]`, 2 in minus-part K(S,3) for `Sha(E)[phi]`).

Missing: an explicit map from a Selmer class to a ternary plane cubic
`aX³+bY³+cZ³+dXYZ=0` with local solubility and global insolubility certificates.
Magma ThreeDescent is not installed; Sage `three_selmer_rank` requires Magma.
We did **not** invent equations. Output: `direct_selmer/torsor_conversion_attempt.json`
(status `BLOCKED_ON_EXPLICIT_3_COVERING_MAP`).

## 4. Lean F3 finite F3 certificate — BUILT and kernel-checked

New Lean 4 core file `E5FiniteCertificate.lean` compiles with no Mathlib, no `sorry`,
no axioms of our own (Lean exit 0). It checks:

- explicit mod-3 tame pairing `v1*t2 - t1*v2`;
- p=7: W_phi and W_phihat orthogonal; p=19: W_phi full, W_phihat zero;
- p=7 annihilator contains/equals the line span;
- abstract exact-dimension squeeze, with the cohomological identity as an **explicit
  premise**, not a proved Galois-cohomology theorem;
- E5 arithmetic squeeze and family/rank-2 count identities.

Still open: full Lean formalization of Galois cohomology, Selmer groups, the descent
exact sequence, and the ternary-cubic torsor certificate for E5.
