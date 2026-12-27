# E5 F2 p=3 local Tate pairing / basis conversion — audit and advance (2026-12-27)

Status: **finite exact-linear-algebra advance, machine-bounded and conditional.**
The previously open wild p=3 F2 local-annihilator/basis-conversion item is now computed
explicitly (and p=2 is also closed in the same finite framework). **BSD remains OPEN; no
Sha finiteness, exact `#Sha`, or global Cassels–Tate value is claimed.** Existing files
were read only; all new work is in this folder.

## Scope / constraints

- New folder only: `research/cqrf/problems/millennium/evidence/e5_f2_p3_open_2026-12-27/`.
- No edits to existing/protected files, no deletions, no git commit/push, no external
  sources. Existing E5/F2/Lean artifacts and vBF (arXiv:1711.02432) text already in the
  repository were read.
- Tools: Python 3.14.8, GP/PARI 2.19.1, python-flint 0.9.0 (Arb). Sage was not available
  on PATH in this environment; the existing Sage `e5_rigorous_bbound` record is known
  invalid (see below).

## 1. Audit: what existed and what was still missing before this run

### 1.1 F2 local Tate pairing

- `e5_local_tate_certificate_2026-12-27.json` (SHA-256 `4ac4e31c...`) records explicit
  direct-script F3 span bases and dimension-sum certificates at p=2,3,7,19:
  `all_duality_sum_ok = true`, but `all_orthogonal_dot = false` and
  `all_span_hat_equals_ann_phi = false`. Its own note says the standard dot pairing in
  those coordinates is **not** the local Tate pairing; exact annihilator matrices require
  a local-duality pairing/basis conversion.
- `e5_f2_tame_pairing_2026-12-27.json` (`7253da88...`) closes only the tame split primes
  p=7,19: `all_tame_checks_pass = true`; both orthogonality and
  `span_hat_equals_annihilator` hold there.
- `e5_local_tate_f2_status_2026-12-27.md:26-35` explicitly lists the remaining F2 needs:
  (1) explicit basis of `H^1(Q_p,E[phi])` vs `H^1(Q_p,E'[phihat])`,
  (2) the local Tate pairing matrix between the dual spaces including p=3 ramified
  filtration and real place,
  (3) exact annihilator matrix and verification that the two local images are exact
  orthogonal complements. It states p=2 and p=3 are not meaningful with standard dot.
- `e5_direct_local_certificate_2026-12-27.md:36-45` records the direct descent result
  `dim Sel^phi = 2`, `dim Sel^phat = 1`, excess 0, complete true, but says local
  completeness is machine-bounded and assumes the direct implementation/precision screen.
- `PENDING_ELEMENTS_UPDATE_2026-12-27.md:5-20` says F2 is partial with **p=3 open**; it
  also corrects that a local Hilbert symbol of two `Sel^phihat` classes is not a global
  Cassels–Tate value (F2 must use the correct dual spaces).
- The old `f2_p3_*` scripts in `research/ops/outbox/` do not fill the gap:
  `f2_p3_certificate.py:88-89` only prints the claimed annihilator dimension;
  `f2_p3_full.py:83-86` says the basis-invariant annihilator is **not printed to a
  certificate file**; `f2_p3_wild.py:67-70` says an explicit construction is required.
- Real place: E5 has E(R) connected (3-divisible local image 0); vBF Example 4.1 notes
  there is no infinite-place contribution for odd p. No matrix needed.

### 1.2 Lean E5 artifacts

- All Lean files are finite arithmetic/data certificates only. Their own boundaries state
  this:
  - `lean/E5LocalTheorems.lean:5-13` and `:137-149` (NOT formalized: elliptic curves,
    Q_p, Kummer maps, Galois cohomology, Selmer groups, descent exact sequences, local
    Tate duality; `DescentInterface` is an explicit hypothesis, not proved).
  - `lean/E5Unit3.lean:10-11` explicitly says the claimed p=3 "annihilator of W_phi has
    dim 3 = h−1" **is not proved there and not established anywhere in the stored data**;
    it only formalizes the Z[w]/9 principal-unit table/norm facts.
  - `lean/E5FiniteCertificate.lean:5-9` covers p=7,19 skew-form checks and a conditional
    dimension squeeze; `lean/E5Certificate.lean:4-9` covers arithmetic/counts;
    `lean_mathlib/E5MathlibLinAlg.lean:15-18` covers only F3 linear algebra on stored
    vectors; `lean_mathlib/E5SocleParity.lean:5-9` covers pure group/alternating-form
    lemmas without the cohomological bridge.
  - Build/axiom logs in `evidence/sha3_lean_certificate_2026-12-27/` show core/Mathlib
    builds and standard axioms (`propext`, `Classical.choice`, `Quot.sound`), no `sorryAx`.
- Missing: full formalization of the cohomological objects and local Tate duality, plus
  integration of any real p=2/p=3 pairing certificate into the existing Lean files. Those
  files were **not edited** in this run.

### 1.3 Saturation

- `e5_saturation_2026-12-27/e5_exact_2sat.json` (`31987991...`): rank 2, generators
  `(-357,756)`, `(-105,4536)` on the scaled short model; all three nonzero mod-2 free
  combinations are not in 2E; conclusion: **free Mordell–Weil index is odd (exact
  2-saturation verified)**. But `not_claimed` explicitly says index 1 is NOT proved,
  CPS/Arb height bound `B_rig` NOT computed, and `M_p` for p=2,3,7 on the scaled model
  remains open.
- `e5_saturation_2026-12-27/e5_mp_diagnostic.json` (`975cb93c...`) has pruned lifting-tree
  diagnostic values `Mp = {2:10, 3:8, 7:2, 19:1}` with `remaining_states = 0`, but its note
  says the CPS/Arb height bound and index-1 proof are not completed.
- `e5_saturation_rerun_2026-12-27.md:14-21`: PARI `ellsaturation(...,10000)` returns the
  same basis/regulator ratio to 60 digits; this is a finite-bound PARI computation, not a
  global saturation proof.
- Missing: odd-prime saturation (e.g. 3-saturation of free part modulo torsion) or a
  rigorous `B_rig < 3`; certified `M_p`/height bound; independent review.

### 1.4 BSD local data and `Omega_E`

- `e5_bsd_local_data_2026-12-27/e5_bsd_local_data.json` (`379c99b2...`) and its `RESULT.md`
  give exact integers: E = 1862a1 `[1,0,1,-75,242]`, disc −182476, torsion 3,
  c_2=2, c_7=3, c_19=1, product 6; E' = 1862a2 `[1,0,1,170,1320]`, disc −1053981376,
  torsion 1, c_2=2, c_7=3, c_19=3, product 18. `ellbsd = Omega * prod(c)/#tors^2` checks
  to >80 digits. `period_note` says `omega1` is a 100-digit decimal, **not
  interval-certified**.
- `e5_rigorous_bbound_CORRECTION_2026-12-27.md` documents that the stored
  `e5_rigorous_bbound.json` is **not** a rigorous enclosure record (Defect A: Sage
  `RealBallField(30)` precision collapse in `ball_contains`; Defect B: stored input radii
  do not cover 53-bit internal errors in Sage routines). Its `one_in_ball/all_ok` flags
  are invalid. Restoring a genuine enclosure requires certified-error recomputation of
  Omega, regulator R, and L''(1) (and the BSD quotient).
- Missing: rigorous interval for Omega (addressable with Arb; done for Omega only below),
  rigorous R and L''(1)/quotient, exact `#Sha`.

### 1.5 Sha / BSD status

- `e5_cassels_tate_residual_ledger_2026-12-27.md:7-15` records audited bound B=3:
  Sha[2]=0 via PARI `ellrank` (machine-bounded, conditional on PARI 2-descent);
  Sha[3]=0 via direct Selmer record + local certificate (machine-bounded, conditional on
  PARI/Galois-cohomology implementation, local Tate-duality identity, rank/generator
  inputs). No p≥5 audit exists. Under finiteness and nondegenerate Cassels–Tate, conditional
  residual `#Sha(E5) ∈ {1} ∪ {n² : n>1, gcd(n,6)=1}`; minimum non-1 element is 25.
- Missing: Sha[p] for p≥5, finiteness, exact `#Sha`, unconditional rank/saturation and
  local-completeness proofs, and formal BSD leading-term proof.

## 2. New p=3 (and p=2) local Tate pairing / basis conversion certificate

Driver: `f2_p3_verify.py` → `e5_f2_p3_certificate.json`; log `f2_p3_verify.log`.
It recomputes the direct-script local spans at p=2,3 (same code path as
`evidence/e5_local_tate_certificate.py`), reruns `sel_phi_direct.run_curve` for E5
(1862a1), and verifies both match the stored JSON/results record:
`dim Sel^phi=2`, `dim Sel^phat=1`, excess 0, complete true; stored and recomputed spans
match (`p=2: W_phi=span{(0,1)}, W_phat=0`; `p=3: W_phi=span{(0,0,0,1)},
W_phat=span{(0,1)}`).

### p=3 wild local field K = Q_3(zeta_3)

Direct script coordinates in `K*/K*^3` are
`(v_lambda mod 3, coefficients of g1=1+lambda, g2=1+lambda^2, g3=1+lambda^3)`,
where `lambda = 1 - zeta_3` is the uniformizer. The vBF Section 1.2 table (9) is stated in
the basis `(lambda, 1-lambda, 1-lambda^2, 1-lambda^3)` (vBF text lines 358-363). The exact
change of basis (columns = h-basis vectors in direct g-coordinates, constants mod 3) is

```
P = [[1,0,0,0],
     [0,2,0,0],
     [0,2,2,0],
     [0,0,0,2]]        (unit-part determinant 2 != 0 mod 3)
```

The vBF table (9) exponents (rows `a`, columns `b`, value `zeta_3^exponent`) are

```
Hh = [[0,0,0,2],
      [0,0,1,0],
      [0,2,0,0],
      [1,0,0,0]]
```

which matches the existing validated implementation
`evidence/sha3_cassels_tate_pairing_2026-12-27/work/ct_setup.gp:145`
(`ct_wildH()=[0,0,0,2;0,0,1,0;0,2,0,0;1,0,0,0]`). Transporting to direct coordinates via
`Hg = P^{-T} Hh P^{-1}` (verified reconstruction `P^T Hg P = Hh`) gives

```
Hg = [[0,0,0,1],
      [0,0,1,0],
      [0,2,0,0],
      [2,0,0,0]]      (skew-symmetric, alternating)
```

The Galois involution `sigma: zeta_3 -> zeta_3^2` has matrix `S` on this basis; its
eigenspaces in `F_3^4` are 2-dimensional:
`V_plus` (fixed) has basis `c3=(2,1,1,0)` (class of rational `3`) and
`c4=(0,0,2,2)` (class of rational `4`), i.e. the image of `Q_3*/Q_3*^3`;
`V_minus` (anti-fixed) has basis `(0,0,0,1)` and `(0,1,1,0)`. The local images satisfy
`W_phi = span{(0,0,0,1)} ⊂ V_minus`, and `W_phihat` in `Q_3` coordinates
`span{(0,1)}` embeds to `span{(0,0,2,2)} = span{c4} ⊂ V_plus`.

Using the local Tate factor `1/[K:Q_3] = 1/2 = 2 mod 3`, the pairing matrix between
`V_minus` (basis `(0,0,0,1),(0,1,1,0)`) and `V_plus` (basis `c3,c4`) is

```
raw Hilbert:      [[1,0],[0,2]]
local Tate:       [[2,0],[0,1]]     (det raw = 2 != 0, perfect)
```

On `W_phi × embedded W_phihat` the pairing matrix is `[[0]]` (orthogonal). The exact
annihilator sets are:

- `Ann_{V_plus}(W_phi) = {(0,0,0,0), (0,0,1,1), (0,0,2,2)} = span{c4} = embedded W_phihat`.
- `Ann_{V_minus}(embedded W_phihat) = span{(0,0,0,1)} = W_phi`.
- `dim W_phi + dim W_phihat = 1 + 1 = 2 = dim H^1(Q_3,Z/3)`.

Thus the p=3 annihilator identity holds as an **exact set equality**, not only as a
dimension-sum check.

### p=2 tame local field K = Q_2(zeta_3)

`K/Q_2` is unramified quadratic, residue field F_4, uniformizer 2. Direct coordinates are
`(valuation mod 3, unit class in {1,w,w^2})`. The tame Hilbert symbol (q=4, m=3,
(q−1)/m=1) has raw exponent `v_b*i_a − v_a*i_b mod 3` (with `i` the F_4* exponent);
local Tate factor is again `1/[K:Q_2]=2 mod 3`. We obtain
`V_plus = span{(1,0)}` (class of 2), `V_minus = span{(0,1)}` (class of w);
`W_phi = span{(0,1)} ⊂ V_minus`, `W_phihat = 0`. The `V_minus × V_plus` matrix is
`raw [[1]]`, local `[[2]]` (nondegenerate); `Ann_{V_plus}(W_phi) = {(0,0)} = W_phihat`;
`dim sum = 1 + 0 = 1 = dim H^1(Q_2,Z/3)`.

### Consolidated finite-prime table (after this run)

| p | place | dim W_phi | dim W_phihat | dim H^1(Q_p,Z/3) | exact annihilator verified | source |
|---:|---|---:|---:|---:|---|---|
| 2 | inert | 1 | 0 | 1 | yes | this run (`p2_tame`) |
| 3 | ramified | 1 | 1 | 2 | yes | this run (`p3_wild`) |
| 7 | split | 1 | 1 | 2 | yes | existing tame JSON, rechecked |
| 19 | split | 2 | 0 | 2 | yes | existing tame JSON, rechecked |

`all_four_finite_primes_exact_annihilator_verified = true` in
`e5_f2_p3_certificate.json`. This does **not** prove the cohomological/local-Tate-duality
theorem or the sampling completeness; those remain assumptions as recorded in the JSON
`assumptions_and_scope`:
- local Tate pairing = Hilbert symbol on `K=Q_p(zeta_3)` via vBF Lemma 1.3 (standard
  external theorem; not formalized here);
- p=3 table (9) transcribed from vBF and matched to existing `ct_setup.gp` `ct_wildH()`;
  not independently derived here;
- p=2 tame symbol standard formula;
- W_phi/W_phihat are the direct script's point-sampled local images
  (3148 p=3 phi points, 1078 p=2 phi points; precision screen as in the existing direct
  certificate; recomputed in this run and matched);
- real place trivial (E(R) connected; `H^1(R,3-torsion)=0` since `|Gal(R)|=2` is prime to 3;
  recorded, not recomputed).

## 3. Arb interval for `Omega_E` (optional item)

Driver: `omega_arb_probe.py` → `e5_omega_arb.json`; log `omega_arb_probe.log`.
Sage was not on PATH; python-flint 0.9.0 / Arb ball arithmetic was used at 300 bits
(root isolation tolerance `1e-60`). For `y^2 = 4(x-e1)(x-e2)(x-e3)` with discriminant < 0
(`e1` real, `e2,e3` conjugate), the real period is computed by the classical AGM formula
`Omega = pi / AGM(sqrt(e1-e2), sqrt(e1-e3))`. The script checks: exact cubic coefficients,
each root ball evaluates to contain 0, root balls pairwise disjoint, unique real root,
conjugate gap `< 1e-50`, positive AGM, real period ball; then checks containment of the
stored 100-digit PARI value.

- E5 = 1862a1 `[1,0,1,-75,242]` (`g(x)=4x^3+x^2-298x+969`):
  `Omega_E ∈ [3.2151943597437570430718039097739793149702904361264574349286855559137877511 +/- 1.74e-74]`
  (radius ~`8.95e-75`); **contains** the stored 100-digit PARI value
  `3.215194359743757043071803909773979314970290436126457434928685555913787751108637416759813526728728846`.
- E' = 1862a2 `[1,0,1,170,1320]` (`g(x)=4x^3+x^2+682x+5281`):
  `Omega_E' ∈ [1.071731453247919014357267969924659771656763478708819144976228518637929250370 +/- 6.30e-76]`
  (radius ~`1.77e-76`); contains stored 100-digit PARI value.

This is a genuine Arb ball enclosure (rigorous conditional on Arb/python-flint
correctness), unlike the earlier invalidated Sage `e5_rigorous_bbound.json`. It certifies
**only Omega**; it does not certify L''(1), the regulator/height determinant, or the full
BSD quotient, and does not repair that JSON.

## 4. Exact remaining-open items after this run

1. **F2 formalization / Lean integration (open):** our p=2/p=3 exact pairing certificate is
   Python F3/exact-arithmetic data, not Lean. Existing Lean `E5Unit3.lean:10-11` still
   says the p=3 annihilator claim is not established there (file untouched); no Lean
   formalization of local Tate duality, Hilbert table (9), or the basis conversion.
2. **F2 conditional assumptions / referee (open):** vBF Lemma 1.3 and table (9) are
   standard external results, transcribed and cross-checked against `ct_setup.gp`, not
   independently proved/refereed here; direct local spans rest on point sampling
   (3148/1078 points) with the direct script's precision screen.
3. **Real place (trivial, recorded only):** E(R) connected, `H^1(R,3-torsion)=0`; no matrix
   needed.
4. **Lean F3 full formalization (open):** elliptic curves, Q_p, Kummer maps, Galois
   cohomology, Selmer groups, descent exact sequence, local Tate duality; `DescentInterface`
   (`E5LocalTheorems.lean:137-149`) remains a hypothesis. Finite certificates remain
   finite-only.
5. **BSD Omega/L-value/regulator/quotient (partially advanced):** `Omega` now has Arb
   intervals; still missing rigorous intervals for `L''(1)`, regulator/height determinant,
   and the full BSD quotient; independent check outside Arb.
6. **E5 saturation (open):** only exact 2-saturation (odd index); index 1 NOT proved.
   Missing odd-prime saturation or rigorous `B_rig < 3`, CPS/Arb height bound, certified
   `M_p` for p=2,3,7 on the scaled model, and independent verification.
7. **E5 Sha / BSD (open):** audited bound B=3 only; no Sha[p] audit for p≥5; Sha
   finiteness and exact `#Sha` open; no unconditional rank/saturation or local-completeness
   proof; BSD remains OPEN. Conditional residual `#Sha ∈ {1} ∪ {n² : gcd(n,6)=1}` (min 25)
   unchanged.
8. **Global Cassels–Tate for E5:** not computed; note `Sel^phihat(E5)` is 1-dimensional, so
   any alternating global CT form on it vanishes; F2 local certificate is **not** a global
   CT value (preserving the `PENDING_ELEMENTS_UPDATE` correction).

## 5. Exact commands run and outputs

Working directory:
`/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/e5_f2_p3_open_2026-12-27`

```bash
/Users/mac/Desktop/QuranFrontier/.venv-millennium/bin/python --version
# Python 3.14.8

/Users/mac/Desktop/QuranFrontier/.venv-millennium/bin/python f2_p3_verify.py 2>&1 | tee f2_p3_verify.log
/Users/mac/Desktop/QuranFrontier/.venv-millennium/bin/python omega_arb_probe.py 2>&1 | tee omega_arb_probe.log
/Users/mac/Desktop/QuranFrontier/.venv-millennium/bin/python audit_existing_e5.py 2>&1 | tee audit_existing_e5.log
```

Environment facts recorded in outputs: GP/PARI 2.19.1 (`/opt/homebrew/bin/gp`),
python-flint 0.9.0, Python 3.14.8. Existing input hashes are in
`e5_f2_p3_certificate.json` (`inputs`), `e5_omega_arb.json` (`inputs`), and
`e5_existing_audit.json` (`existing_artifact_hashes`).

## 6. Files created in this folder

- `RESULT.md` — this report.
- `f2_p3_verify.py` — exact p=3 basis-conversion/annihilator and p=2 tame-symbol driver.
- `e5_f2_p3_certificate.json` — machine-readable certificate (spans, P, Hh, Hg, sigma,
  eigenspaces, embeddings, pairing matrices, annihilator sets, consolidated table,
  assumptions, hashes).
- `f2_p3_verify.log` — stdout log of the run.
- `omega_arb_probe.py` — Arb AGM real-period probe.
- `e5_omega_arb.json` — machine-readable Arb interval enclosures for `Omega_E`, `Omega_E'`.
- `omega_arb_probe.log` — stdout log.
- `audit_existing_e5.py` / `audit_existing_e5.log` / `e5_existing_audit.json` — read-only
  audit of existing artifacts + exact remaining-open list.
- `SHA256SUMS` — hashes of new artifacts.
