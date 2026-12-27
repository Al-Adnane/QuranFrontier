# Agent 08 — Cycle 1: Non-obvious routes to odd-primary Sha bounds without a rational 3-isogeny

Phase 2 Track 2B. Date: 2026-12-27. Curves: y^2 = x^3 + Ax + B, rank 3, torsion 1, w = -1, Sha[2^inf] = 0, saturation index 1 (p < 10000), ellisomat(E,3,1) = ellisomat(E,0,1) = 1 class (no rational isogeny).

| # | (A,B) | N |
|---|-------|---|
| 1 | (-16,1) | 65428 |
| 2 | (-13,4) | 66848 |
| 3 | (14,1) | 88024 |
| 4 | (19,16) | 274784 |

**Bottom line: no route currently yields a theorem pinning Sha[3] (or Sha[p], odd p) for these four curves.** The only route that could give a theorem is general 3-descent proving dim_{F_3} Sel_3(E) = 3; it is blocked by verified structural facts (no 3-isogeny over any field of degree < 4, full PGL(2,3) projective image) plus the absence of Galois-cohomology/Selmer machinery in PARI 2.19.1. Parity theorems are structurally incapable (see §2); the Iwasawa route is killed by verified supersingularity at 3 (§5). No fake 3-descent was run; no Sha[3] = 0 is claimed.

---

## 1. Verified local data (PARI/GP 2.19.1, /opt/homebrew/bin/gp, exact outputs)

Environment notes: this build (compiled Nov 14 2026, arm64) fails to parse multi-line `for(` loops inside .gp files (parser stops at "unexpected end of file"); all scripts were rewritten as single-line statements. It also lacks `polresultant` and `poldiscriminant` ("not a function in function call"); the 3-division-field discriminant was obtained via `nfdisc` instead. `default(parisizemax,1000000000)` set as instructed.

### Curve 1: (A,B) = (-16,1)
```
N=65428 factor=[2, 2; 11, 1; 1487, 1]        (N = 2^2 * 11 * 1487)
w_global=-1
  w_2=-1 e=2          (additive reduction at 2 => NON-semistable)
  w_11=1 e=1          (multiplicative)
  w_1487=-1 e=1       (multiplicative)
w_3=1                 (good reduction at 3)
disc_model=261712 factor=[2, 4; 11, 1; 1487, 1]   (v_3(disc) = 0)
torsion=1
#E(F3)=7 a3=-3 supersingular_at_3=1
psi3 factors: deg=4 mult=1 f=3*x^4 - 96*x^2 + 12*x - 256   (IRREDUCIBLE over Q)
  polgalois=[24, -1, 5, "S4"]
analytic_rank=3 L1=44.178861742581283663011262423768116168
nfdisc(3-division field) = [-1, 1; 2, 2; 3, 3; 11, 2; 1487, 2]   (3 ramifies, v_3 = 3)
```

### Curve 2: (A,B) = (-13,4)
```
N=66848 factor=[2, 5; 2089, 1]               (N = 2^5 * 2089)
w_global=-1
  w_2=-1 e=5          (additive at 2 => NON-semistable)
  w_2089=-1 e=1       (multiplicative)
w_3=1
disc_model=133696 factor=[2, 6; 2089, 1]
torsion=1
#E(F3)=7 a3=-3 supersingular_at_3=1
psi3 factors: deg=4 mult=1 f=3*x^4 - 78*x^2 + 48*x - 169   (IRREDUCIBLE)
  polgalois=[24, -1, 5, "S4"]
analytic_rank=3 L1=46.595827025034489317849361218013423019
```

### Curve 3: (A,B) = (14,1)
```
N=88024 factor=[2, 3; 11003, 1]              (N = 2^3 * 11003)
w_global=-1
  w_2=1 e=3           (additive at 2 => NON-semistable)
  w_11003=1 e=1       (multiplicative)
w_3=1
disc_model=-176048 factor=[-1, 1; 2, 4; 11003, 1]
torsion=1
#E(F3)=7 a3=-3 supersingular_at_3=1
psi3 factors: deg=4 mult=1 f=3*x^4 + 84*x^2 + 12*x - 196   (IRREDUCIBLE)
  polgalois=[24, -1, 5, "S4"]
analytic_rank=3 L1=45.876136439476836810212156614894550246
```

### Curve 4: (A,B) = (19,16)
```
N=274784 factor=[2, 5; 31, 1; 277, 1]        (N = 2^5 * 31 * 277)
w_global=-1
  w_2=1 e=5           (additive at 2 => NON-semistable)
  w_31=1 e=1          (multiplicative)
  w_277=1 e=1         (multiplicative)
w_3=1
disc_model=-549568 factor=[-1, 1; 2, 6; 31, 1; 277, 1]
torsion=1
#E(F3)=4 a3=0 supersingular_at_3=1
psi3 factors: deg=4 mult=1 f=3*x^4 + 114*x^2 + 192*x - 361   (IRREDUCIBLE)
  polgalois=[24, -1, 5, "S4"]
analytic_rank=3 L1=101.75389103427520006557600533282661038
nfdisc(3-division field) = [-1, 1; 2, 6; 3, 3; 31, 2; 277, 2]   (3 ramifies, v_3 = 3)
```

Consistency checks: torsion = 1 and analytic rank = 3 confirmed independently for all four (matches given data). w_global = -1 for all four; the product of finite local root numbers is +1 for each curve (c1: (-1)(1)(-1); c2: (-1)(-1); c3: (1)(1); c4: (1)(1)(1)), and the global -1 comes from the archimedean factor eps_inf = -1 — consistent with the functional equation. The second component printed by `ellanalyticrank` is PARI's normalized leading-derivative value (since rank 3 forces L(E,1) = 0 exactly); reported raw, not interpreted as L(E,1).

Three verified structural facts driving everything below:

- **(F1) psi_3 = 3x^4 + 6Ax^2 + 12Bx - A^2 is irreducible over Q for all four curves**, with Galois group S_4 (polgalois = [24,-1,5,"S4"]). Consequence: every root generates a degree-4 field, so psi_3 has no root in any K with [K:Q] < 4. A cyclic 3-isogeny over K exists iff E[3] contains a Gal_K-stable line iff psi_3 has a root in K (the four lines of E[3] correspond to the four x-coordinates of the ± 3-torsion pairs = the four roots of psi_3). Hence: **none of the four curves has a 3-isogeny over any number field K of degree 1, 2, or 3.** This kills isogeny-based 3-descent and every base-change-to-lower-degree workaround, and confirms/strengthens the earlier ellisomat(E,3,1) = 1 class check.
- **(F2) polgalois = S_4 = PGL(2,3)**: the mod-3 representation has full projective image. H^1(Q, E[3]) is the generic, undecomposed case — no eigen-decomposition, no rational line to descend along, even over quadratic/cubic extensions.
- **(F3) all four curves are supersingular at 3**: #E(F_3) = 7, 7, 7, 4, i.e. a_3 = -3, -3, -3, 0, all ≡ 0 mod 3. Also: all four have additive reduction at 2 (e_2 = 2, 5, 3, 5), hence are non-semistable; 3 is a prime of good reduction (v_3(disc) = 0); w_3 = +1. Additionally the 3-division field is ramified at 3 (v_3(nfdisc) = 3 for curves 1 and 4; tested for both, expected for all by the same a_3 ≡ 0 mechanism) even though reduction at 3 is good.

---

## 2. Route A — parity theorems (Dokchitser–Dokchitser, Nekovar): structurally incapable

What a parity theorem can give here: with rank = 3 (verified) and E(Q)[3] = 0 (torsion 1), the exact sequence
0 → E(Q)/3E(Q) → Sel_3(E) → Sha[3] → 0   (Sel_3 = locally-soluble 3-coverings; exact, surjectivity onto Sha[3] standard)
gives dim_{F_3} Sel_3 = 3 + dim_{F_3} Sha[3], so the parity of dim Sel_3 (which the Dokchitser–Dokchitser p-parity theorems and Nekovar-style results constrain via root numbers and local Tamagawa data) pins **dim_{F_3} Sha[3] mod 2 only**.

Why this can never yield Sha[3] = 0: Sha[3] = 0 (dim 0) and Sha[3] ≅ (Z/3)^2 (dim 2) are both even-dimensional. Every parity theorem sees only the class mod 2, so no parity statement can distinguish them, and a fortiori none can force dim = 0. The same objection kills any "parity of Sha[p]" argument for odd p.

Hypothesis check (moot given the above, but recorded): all four curves have additive reduction at 2 (e_2 = 2,5,3,5), hence are non-semistable; the clean semistable formulation of the Dokchitser–Dokchitser parity theorems does not apply verbatim — a version with careful local analysis at 2 would be needed. w = -1 (verified) is consistent with odd analytic rank (rank 3 ✓); there is no parity tension to exploit.

**Verdict: no theorem, and structurally impossible — parity arguments cannot prove Sha[3] = 0.**

---

## 3. Route B — general 3-descent via cubic étale algebras / 3-coverings: the only route that could give a theorem; blocked

Framework: Sha[3] = 0 ⇔ dim_{F_3} Sel_3(E) = 3 (since dim E(Q)/3E(Q) = rank + dim E(Q)[3] = 3). A 3-Selmer class is an everywhere-locally-soluble 3-covering, i.e. a class in H^1(Q, E[3]) with local conditions, parametrized by cubic étale Q-algebras plus torsor data; global/local solubility of an individual covering reduces to cubic Thue/norm equations over Q and Q_v.

What PARI 2.19.1 can do toward this (capability audit):
- `polgalois` — done (§1): S_4 for all four; this is the input deciding that the descent is in the generic hard case (F2).
- `nfinit` / `nfdisc` / `polcompositum` — field arithmetic for individual candidate coverings (cubic resolvents, composita, discriminants); used here only to get the 3-division-field discriminant (ramification at 3, F3).
- `thue` / `thueinit` — solve cubic Thue equations: the right tool for the global-solubility step of one given covering.
- `polrootsmod` + Hensel lifting — local solubility over Q_p for a given covering.

What is missing (verified, not assumed): PARI has **no general n-Selmer / Galois-cohomology routine** (this build additionally lacks `polresultant` and `poldiscriminant` entirely). The missing step is the *enumeration* of candidate classes in H^1(Q, E[3]) satisfying the local conditions — i.e. the parameterization that Magma's `SelmerGroup(E,3)` or Sage's 3-descent provides. With `thue`/`nf` one can then decide solubility of each candidate, but PARI cannot generate the candidate list. A manual enumeration (searching cubic étale algebras of bounded discriminant) is not a proof and is not feasible inside the 10-minute budget.

Verified obstructions specific to these curves:
1. **(F1)** No 3-isogeny over any K of degree < 4 ⇒ the cheap isogeny-descent route (which bounds Sel_3 via the 3-isogeny exact sequences, and which is how most explicit 3-Selmer computations are anchored) is unavailable; base change to a quadratic/cubic field where an isogeny appears is impossible.
2. **(F2)** Full PGL(2,3) projective image ⇒ H^1(Q, E[3]) does not decompose; no rational line, no eigen-components to descend over.
3. **(F3)** The 3-division field is ramified at 3 (v_3(nfdisc) = 3) despite good reduction at 3, so the local analysis at 3 (the prime that matters for Sha[3]) involves ramified classes in the ambient H^1 even though Sha[3] classes themselves are unramified.

**Verdict: feasible in principle only with Magma/Sage (`SelmerGroup(E,3)`) or a hand-rolled Galois-cohomology enumeration + per-class `thue`/`nf` checks — outside PARI and outside this budget. No 3-descent was faked; nothing here establishes Sha[3] = 0.**

---

## 4. Route C — BSD quotient / square-theorem / parity constraints: consistency only

- **Square theorem (Cassels–Tate pairing, classical; Cassels/Tate):** for odd p, if Sha[p] is finite then #Sha[p] is a perfect square, because the Cassels–Tate pairing restricts to a non-degenerate alternating form on Sha[p] (a symplectic F_p-space). Hence #Sha[3] ∈ {1, 9, 81, ...}. This is a genuine unconditional constraint *conditional on Sha[3] being finite* — and finiteness of Sha[3] is itself not known for rank-3 curves (Kolyvagin's finiteness covers rank ≤ 1 only).
- **BSD quotient #Sha_pred = 1** (given; established by other agents): consistent with Sha[3] = 0, and also consistent with Sha[3] ≅ (Z/3)^2 and #Sha = 9 *if* the analytic prediction is not exact — but asserting exactness of the analytic prediction is BSD itself. So the analytic data + square theorem give a consistency check (the predicted value 1 is a square, as it must be), not a proof.
- **Parity:** dim_{F_3} Sha[3] even is automatic from the square theorem; the parity route of §2 adds nothing on top.
- A square/nonsquare or 2-adic argument on the BSD quotient cannot constrain Sha[3] beyond "a square": 1, 9, 81 all pass.

**Verdict: no theorem; useful as a sanity filter only (it rules out #Sha[3] = 3, 27, ... as impossible values).**

---

## 5. Route D — Iwasawa / Kolyvagin-style results: verified hypotheses fail

- **Kolyvagin (1989/90):** Heegner-point / derivative-class machinery bounds Sha for analytic rank ≤ 1. Rank 3 is out of range. Heegner constructions produce rank ≤ 1 data; nothing known feeds rank 3.
- **Rubin (CM, imaginary quadratic fields):** inapplicable — requires complex multiplication and an imaginary quadratic base field with extra hypotheses; these are Q-curves with full mod-3 projective image (F2), generic/non-CM in behavior. Not applicable unconditionally here.
- **Kato Euler system / Perrin-Riou (p-adic L-function, Beilinson elements):** the usable Sha(p) ⊗ Q_p/Z_p bounds require **good ordinary reduction at p** plus non-degeneracy (p-adic regulator / L-function) conditions. **(F3) verifies all four curves are supersingular at 3** (a_3 ≡ 0 mod 3: #E(F_3) = 7,7,7,4), so the ordinary hypothesis fails at p = 3 — the standard route is excluded outright. The p = 3 supersingular Iwasawa theory (Pollack +/-, Pettet, minus/plus Selmer groups) is a different, substantially harder framework, and carries no unconditional rank-3 Sha bound.
- **Kolyvagin systems of rank ≥ 2** (Rubin's framework and recent explicit constructions): no unconditional Sha bound exists for specific rank-3 curves over Q.
- Even granting an Iwasawa main conjecture in some special case, extracting #Sha[3] = 0 requires the full exact main conjecture plus control theorems — far beyond the verified hypotheses (and blocked at p = 3 by supersingularity anyway).

**Verdict: no theorem; supersingularity at 3 (F3) is a hard, verified obstruction to the p = 3 p-adic Hodge route, and rank 3 is beyond every unconditional finiteness/bound result.**

---

## 6. Exact obstruction (statement of record)

No unconditional theorem bounds Sha[3] for these four curves. Rank 3 is beyond Kolyvagin (rank ≤ 1) and Rubin (CM/imaginary quadratic); Kato/Perrin-Riou require good ordinary reduction at p, but all four curves are supersingular at 3 (a_3 ≡ 0 mod 3, verified via #E(F_3) = 7,7,7,4); parity theorems constrain only dim_{F_3} Sha[3] mod 2, which cannot distinguish Sha[3] = 0 from Sha[3] ≅ (Z/3)^2; the Cassels–Tate square theorem is consistent with #Sha_pred = 1 but does not pin it. The only computational route — 3-descent proving dim_{F_3} Sel_3(E) = 3 — is blocked by (a) psi_3 irreducible over Q ⇒ no 3-isogeny over any field of degree < 4 (verified; kills isogeny-descent and base-change workarounds), (b) full PGL(2,3) projective image, polgalois = S_4 (verified; H^1 does not decompose), and (c) PARI 2.19.1 lacks Galois-cohomology / n-Selmer machinery (confirmed missing polresultant, poldiscriminant; no Selmer routines); the candidate-covering enumeration step requires Magma/Sage or manual cohomology, outside this budget.

## 7. Recommended next step

If Magma or Sage becomes available in a later cycle: run `SelmerGroup(E,3)` (or explicit 3-descent via cubic Thue equations) on the four curves. A result of dim Sel_3 = 3 proves Sha[3] = 0; dim 5 proves Sha[3] ≅ (Z/3)^2 and would contradict the analytic prediction #Sha_pred = 1 (forcing a re-examination of the analytic side). Do not spend further cycles on parity or Iwasawa routes for this objective.
