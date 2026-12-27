# Blocked and deferred pipeline items (2026-12-27)

Status: planning/honesty record. Nothing here is proved; BSD remains OPEN.

## Immediate items closed locally

- **I-1 direct Selmer:** done on all 3,827 family curves (0 mismatches/errors/incomplete).
- **I-2 E5 local certificate:** extracted and documented in
  `e5_direct_local_certificate_2026-12-27.md`; local Tate-duality sums are complete at
  p=2,3,7,19.
- **Rank-2 excess-2 controls:** direct Selmer check on all 10 controls, side
  identification, and explicit Selmer/cohomology classes are in
  `sha3_rank2_controls_2026-12-27/direct_selmer/`.

## Conditionally documented

- **I-3 Cassels–Tate residual:** `e5_cassels_tate_residual_ledger_2026-12-27.md`.
  Audited bound is B=3 (Sha[2]=0 via PARI ellrank; Sha[3]=0 via direct descent).
  Under finiteness and nondegenerate Cassels–Tate pairing:
  `#Sha(E5) in {1} U {n^2 : n>1, gcd(n,6)=1}`. **No B=7/11 audit exists**, and the
  `(B+1)^2` shorthand in the v2 plan is wrong: the minimum after B is the square of the
  next prime greater than B (B=7 -> 121, B=11 -> 169).

## Blocked / not overclaimed

1. **Unconditional E5 Sha[3]=0 / first unconditional rank-2 BSD component (III-1):**
   - exact saturation beyond `ellsaturation` bounds is not proved; the separate M1 line
     has exact 2-saturation and Arb certificate for E1–E4, but E5's full exact
     saturation/regulator proof and Müller–Stumpe hypothesis check remain unfinished;
   - matching a height determinant to the analytic regulator numerically is not a proof;
   - the local-image/direct-Selmer certificates are machine-bounded and depend on
     PARI/Galois-cohomology implementations and rank input.
   - Verdict: keep **machine-bounded / conditional**; do not write "unconditional".

2. **II-1/II-2 full Selmer-dimension sweep (`delta_3`, `rho_k`, gap statistic):**
   - no repository/temp script for the proposed `delta_3` sweep was found;
   - full `dim Sel_3` requires Magma's ThreeDescent or an equivalent 3-covering engine
     (Sage's `three_selmer_rank` needs Magma, not installed);
   - pilot for `E_t: y^2=x^3+t*x+1` at T=10^3 and T=10^4 computed rank/root number/s
     only (`weiss_zou_pilot_2026-12-27/`); `delta_3` is explicitly null;
   - T=10^5/10^6 not run.

3. **Explicit genus-1 torsor equations for the rank-2 Sha[3] classes (III-2):**
   - explicit Selmer/cohomology classes are extracted for all 10 controls;
   - converting them to a genus-1 curve with local-solubility certificates is not done;
   - this requires an explicit 3-covering construction (Magma/3-descent), not present.

4. **Lean 4 formalization (V-1):** deferred; requires Mathlib Galois cohomology for
   elliptic curves and a formalized descent exact sequence; target E5 if/when ready.

5. **Beilinson–Bloch / diagonal cycle height (IV-2):** deferred (unknown timeframe);
   E5 now provides a numerical target once an exact regulator/L-value comparison is
   formalized.

## Related exact-saturation status

`evidence/mw_saturation_exact_2saturated.json` records exact rational-root 2-saturation
for E1–E4 plus Arb interval certificates (index=1, B<3; B<2 for curve1), with remaining
M1 work being the written M_p/Müller–Stumpe hypothesis check and independent review.
This is separate from E5's saturation and does not by itself give an unconditional E5
theorem.
