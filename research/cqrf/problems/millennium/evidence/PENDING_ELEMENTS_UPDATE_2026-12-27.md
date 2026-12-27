# Five pending elements — corrected status after Cassels–Tate type-error fix

Date: 2026-12-27. Internal, machine-bounded. BSD remains OPEN. Only 3-torsion claims.

## 1. F2 exact local Tate annihilator (all bad primes)

- Verified at the tame split primes p=7,19 for E5: skew Hilbert pairing matrix and
  annihilator equality.
- p=2: reduced to 1-dimensional case, zero dual span; coordinate basis conversion noted.
- p=3: wild principal-unit/pairing construction not completed for the actual needed
  local Tate pairing.
- **Correction:** the local Hilbert symbol on two classes in `Sel^phihat(E')` is not a
  Cassels–Tate pairing value; see item 4. F2 must be tied to the correct dual spaces,
  one from `H¹(E[φ])` and one from `H¹(E'[hatφ])`, or to the full 3-covering lift.
  In particular, for `r2_11_630` the naive global cup product of the two φ̂-classes
  `[7],[5]` is zero because the Weil pairing is trivial on `E'[φ̂] × E'[φ̂]`, but that
  cup product is not the full Cassels–Tate pairing (a secondary/Poitou–Tate pairing);
  the value of the full CT pairing on `[7],[5]` is **not computed** and is not forced
  to vanish. CT is not needed for nontriviality.
- Status: **partial; p=3 open**.

## 2. F3 Lean 4 certificate

- `E5Certificate.lean`: arithmetic squeeze and counts; compiles with bare Lean core
  (no Mathlib, no `sorry`, no own axioms).
- `E5FiniteCertificate.lean`: mod-3 tame pairing checks for p=7,19 and finite
  exact-dimension squeeze with cohomological identity as explicit premise; compiles.
- Not formalized: elliptic curves, Galois cohomology, Selmer groups, descent exact
  sequence, ternary-cubic torsor.
- **Clarification:** the “socle” statement “torsion + X[3]=0 ⇒ X=0” is false; correct
  target is 3-primary torsion/no element killed by 3 ⇒ no element killed by 3^n.
- Status: **finite core certificates done; full F3 open**.

## 3. Exact BSD arithmetic/local data for E5

Built `e5_bsd_local_data_2026-12-27`:

- E5 = 1862a1: minimal model `[1,0,1,-75,242]`, discriminant -182476,
  torsion Z/3, c_2=2, c_7=3, c_19=1, Tamagawa product 6,
  Ω_E = 3.215194359743757... (100-digit).
- E' = 1862a2: minimal model `[1,0,1,170,1320]`, torsion 1, c_2=2, c_7=3, c_19=3,
  Tamagawa product 18, Ω_E' = 1.071731453247919... (100-digit).
- Checked `ellbsd(E)=Ω_E*6/3^2` and `ellbsd(E')=Ω_E'*18` to >80 digits.
- E5 exact 2-saturation verified; pruned M_p diagnostic values computed.

Missing:

- rigorous Arb interval for Ω (currently 100-digit decimal, not interval-certified);
- full exact index-1 saturation / CPS-Arch height bound for E5 (blocked by scaled-model
  height bound; exact 2-saturation alone only gives odd index);
- exact #Sha (or bounds); therefore no exact BSD leading-term RHS.
- Status: **local-data and 2-saturation package built; full constant package open**.

## 4. Rank-2 excess-2 candidate certification

Candidate `r2_11_630`:

- Direct Selmer: dim Sel^φ=1, dim Sel^hatφ=4, excess 2, complete true.
- Image dimensions: E'/φE =1, E/hatφE' =2; excess side is
  `Sha(E')[phihat]` dimension 2.
- **Step 1 completed independently:** `r2_11_630_selmer_image_check.json` verifies
  for saturated and raw generators at S={2,3,5,7,15679} that the α-image has dimension 2
  and representatives x=7, y=5 are outside the image and independent modulo it.
- **Correction:** the previous "tame Cassels–Tate pairing" matrix on x=7,y=5 is
  type-invalid as a Cassels–Tate value: both lie in `Sel^phihat(E')`; the local Tate
  pairing requires one class from `H¹(E[φ])` and one from `H¹(E'[hatφ])`. That JSON is
  marked `valid_cassels_tate_purpose: false` and is only a local Hilbert-symbol
  diagnostic. The naive global cup product of `[7],[5]` via `E'[φ̂] ⊂ E'[3]` is zero
  on the coefficient level, but the full Cassels–Tate pairing on `Sha(E')` is a
  secondary/Poitou–Tate pairing and its value on `[7],[5]` is **not computed**; no
  full-CT vanishing is inferred. See `sha3_pairing_conflict_2026-12-27/RESULT.md`.
- **E-side consistency resolved** (`r2_11_630_consistency_2026-12-27.md`):
  `dim Sel^φ(E)=1` is correct. Minus-part `K(S,3)` has basis `w, π7/σπ7, π15679/σπ15679`;
  local conditions at 2,3,5,7 reduce to RREF `[[1,0,1],[0,1,0]]`, kernel `[2,0,1]`.
  The sole line is `x = w²·π15679/σπ15679` (the cyclic cubic class from
  `Q(ζ_15679)^+`, which has a unique order-3 quotient because `(p−1)/2 = 7839` is
  cyclic); it is also the image of a rational point (`α'(Gp)·x²` is a cube in K), so
  `Sha(E)[φ]=0`. The earlier `dim Sel^φ≥3` count double-counted this single F3-line
  (two nonzero scalar multiples `x,x²`). The BSD-conditional oracle has
  `Sha_an(E)=1`, `Sha_an(E')=9`; if `#Sha(E')=9`, CT on `Sha(E')[3] = Sha(E')[φ̂]`
  (dimension 2) must be nonzero. By the Poitou–Tate rank formula in
  `sha3_pairing_conflict_2026-12-27/RESULT.md`, a vanishing restricted form would force
  `Sha(E)[3]` of dimension 2 (while `Sha(E)[φ]` stays 0); over finite Sha it would also
  force the 3-primary part of `Sha(E')` to have exponent ≥9.
- **Q4 correction:** the second 3-torsion point is not rational; the 3-division
  polynomial factors as `x·(3x³+121x²+20790x+1190700)`, and PARI reports the cubic
  irreducible over Q.
- **Torsors constructed:** `sha3_cassels_tate_2026-12-27` gives
  `7X³ + Y³ + 90Z³ − 11XYZ = 0` and `5X³ + Y³ + 126Z³ − 11XYZ = 0`, both
  everywhere locally soluble (smooth points at 2,3,5,7,15679; Hensel to p^12;
  infinity; smooth away from S) and independent modulo the rational image. See
  `r2_11_630_WITNESS_NOTE_2026-12-27.md`. This proves nontrivial `Sha(E')[φ̂]`
  without CT. The same Tate-normal-form Cassels–Fisher map now gives explicit
  locally soluble torsors for all seven other `Sha(E')[φ̂]` rank-2 controls:
  `r2_rank2_seven_torsors_2026-12-27/RESULT.md` (all pass local S, Jacobian = E').
  Only the two `Sha(E)[φ]`-side controls (`r2_124_239`, `r2_159_449`) still need
  the dual/minus-part torsor model.
- **Not done:** full Cassels–Tate pairing value; exact `#Sha`/exponent; rigorous
  interval rank certificate for this specific curve.
- Status: **nontrivial Sha(E')[φ̂] established by descent and explicit locally
  soluble torsors; full CT / exact #Sha open.**

## 5. F1 strata-conditioned sieve / boundary question

- E_t family pilot computed at T=10³ (2,001 curves) and T=10⁴ (20,001 curves): rank,
  root number, torsion, 2-Sha indicator; no `dim Sel_3`/`delta_3` because full 3-descent
  engine is unavailable.
- Boundary falsification sample: 720 generation-box rank-2 candidates in [500k,1M]
  evaluated by BSD-conditional oracle; 0 positives, 720 negatives.
- Rank-2 candidates above 500k include direct-Selmer excess-2 curves; minimum candidate
  conductor 3,292,590; no “smallest known” claim until obstruction certified.
- Status: **pilot/falsification only; full Sel_3 sweep open**.

## Result, 2026-12-27 (appended after the correction above; earlier text unchanged)
The Cassels-Tate pairing on Sel^phihat(E') = <2,3,5,7> for r2_11_630 was computed (evidence/sha3_cassels_tate_pairing_2026-12-27/RESULT.md) by implementing the algorithm of van Beek and Fisher (arXiv:1711.02432, Definition 1.2 and Section 2.3) in PARI/GP. The implementation was first validated on their Example 4.2 (curve 24060f): the global matrix agrees with the published matrix up to the overall sign (a convention, their Remark 1.4), the local matrices at 2, 3 and 5 are each exactly minus the published ones, and a 51-test battery passed (alternating, bilinear, independent of the lift, the local point and the prime; four planted errors detected; seven curves with trivial Sha give the zero matrix).
For r2_11_630 the matrix (rows x, columns y, in the order 2, 3, 5, 7, mod 3) is [[0,1,1,0],[2,0,2,2],[2,1,0,2],[0,1,1,0]]. It is alternating of rank 2 (rechecked independently mod 3 by the main session), the point classes 3*5^2*7 and 2^2*7 lie in its kernel, and the pairing of the classes 7 and 5 is non-zero. The local terms are non-zero at 2, 3, 5, 7 and zero at 15679. A pairing of rank 0 is excluded. With Sha(E)[phi] = 0 and the rank formula dim Sha(E)[3] = dim Sha(E')[phihat] - rank P (Creutz-Miller (2.2) and Remark 2.4), this gives Sha(E)[3] = 0 and Sha(E')[3] = (Z/3)^2, consistent with the BSD-conditional analytic values Sha_an(E) = 1 and Sha_an(E') = 9. This is a statement about 3-torsion only. It does not prove that Sha is finite, and BSD stays OPEN.
Limits: the second published example (63531c, the mu_3 non-split case) was not reproduced; the pairing on the E side (r2_124_239) and for the 28 rank-1 controls was not run; the number-field computations assume GRH-level correctness, with every norm solution and lift condition checked exactly.
