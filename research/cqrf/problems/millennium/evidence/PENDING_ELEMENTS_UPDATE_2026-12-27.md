# Five pending elements — current status after 2026-12-27 workstreams

Date: 2026-12-27. Internal, machine-bounded. BSD remains OPEN. Only 3-torsion claims.
Earlier text of this file is retained in git/audit history; this is the current status.

## 1. F2 exact local Tate annihilator (all bad primes)

**DONE (finite exact arithmetic, machine-bounded).** See `e5_f2_p3_open_2026-12-27/`.

- Tame split primes p=7,19: skew Hilbert pairing matrix and annihilator verified.
- p=2: reduced to 1-dimensional case; zero dual span; p=2 tame-symbol annihilator closed.
- p=3 wild: exact change matrix between direct basis `(lambda,1+lambda,1+lambda^2,1+lambda^3)`
  and vBF basis `(lambda,1-lambda,1-lambda^2,1-lambda^3)` computed; vBF table (9)
  transported to direct coordinates; `K*/K*^3 = V_plus + V_minus`; exact
  `W_phihat = Ann_{V_plus}(W_phi)` with dims 1+1=2.
- Conditional on vBF Lemma 1.3/table (9) and the direct point-sampled local images;
  not Lean-formalized. For `r2_11_630`, the naive Hilbert/cup product is not the full
  Cassels-Tate pairing; the actual CT pairing was later computed separately (item 4).

## 2. F3 Lean 4 certificate

- `E5Certificate.lean`: arithmetic squeeze and counts; bare Lean core, no `sorry`.
- `E5FiniteCertificate.lean`: mod-3 tame pairing checks for p=7,19 and finite
  exact-dimension squeeze with cohomological identity as explicit premise; compiles.
- Not formalized: elliptic curves, Galois cohomology, Selmer groups, descent exact
  sequences, ternary-cubic torsors. Full F3 remains open.
- Socle correction retained: use 3-primary/no element killed by 3, not false
  "torsion + X[3]=0 => X=0".

## 3. Exact BSD arithmetic/local data for E5

- E5 = 1862a1, minimal `[1,0,1,-75,242]`, torsion Z/3, Tamagawa product 6,
  Omega_E = 3.215194359743757...; E' = 1862a2, torsion 1, Tamagawa product 18,
  Omega_E' = 1.071731453247919...
- 2026-12-27: Arb ball enclosures (300-bit) computed in `e5_f2_p3_open_2026-12-27/`:
  Omega_E5 interval containing stored value (radius ~1.74e-74); Omega_E' interval
  (radius ~6.30e-76). Omega-only; L''(1)/regulator/BSD quotient not interval-certified.
- Still missing: full exact index-1 saturation/CPS height bound; exact #Sha/bounds;
  full BSD constant package. E5 exact 2-saturation and pruned M_p diagnostics remain.

## 4. Rank-2 excess-2 candidates (all 17 positives)

**Completed coverage (machine-bounded):**
- 17 positives = 10 part-1 + 7 part-2; 13 `Sha(E')[phihat]` side, 4 `Sha(E)[phi]` side.
- Direct Selmer dims/sides/explicit class reps and independence for 17/17 in
  `r2_rank2_part2_positives_2026-12-27/` (unified table); 34 reps total.
- Explicit locally soluble torsors for all 17: 13 E'-side (r2_11_630 + seven part-1
  + five part-2) and 4 E-side (`r2_124_239`, `r2_159_449`, `r2_155_1331`,
  `r2_174_1009`); authoritative inventory in `TORSOR_CONSOLIDATION_2026-12-27.md`
  with subsequent update. All local/Jacobian/Selmer checks per folder.
- `r2_11_630` Cassels-Tate pairing (vBF 2.3, E'  side/Q(S,3)) computed in
  `sha3_cassels_tate_pairing_2026-12-27/RESULT.md`: alternating rank 2 on
  `<2,3,5,7>`, Sha block `<7,5>` = [[0,1],[2,0]], point classes in kernel;
  gives Sha(E)[3]=0, Sha(E')[3]=(Z/3)^2. vBF Example 4.2 reproduced 51-test battery.
- E-side vBF 2.2 prototype in `sha3_ct_mu3_prototype_2026-12-27/`: dual fields/basis
  for r2_124_239; reproduced vBF Example 4.1 matrix [[0,1],[2,0]] (both local matrices
  with vBF small b_i); r2_124_239 Sel^phi 4x4 matrix alternating rank 2, radical =
  image(E'(Q)), Sha reps pair nontrivially. Prototype caveats: PARI rnfisnorm/class
  group GRH-level internals, local points search, sign convention, not externally
  validated; not promoted to peer-reviewed result.
- Q4 correction verified: second 3-torsion point of r2_11_630 not rational; cubic
  `3x^3+121x^2+20790x+1190700` irreducible.
- Still missing: full CT for remaining E-side/part-2 controls (only prototype for
  r2_124_239), exact #Sha/exponent, finiteness, independent exact rank interval/cert
  where noted, and external validation.

## 5. F1 strata-conditioned sieve / boundary question

- E_t family pilot T=10^3 (2,001 curves) and T=10^4 (20,001 curves): rank, root number,
  torsion, 2-Sha indicator; no dim Sel_3/delta_3 (no 3-descent engine).
- Q4 boundary falsification sample 720 curves [500k,1M] all negative (BSD-conditional).
- Forced controls added: rank-0 arm 75/75 (|t|=5, rank0, Sha_an(E')=81, excess 4,
  C1/C2/C3 pass); rank-2 probe 43/43 (|t|=5, excess 2, corrected-input oracle
  resolves 43/43 post hoc, C2 pass). Separate tables; no detection claim.
- 17 previous oracle-unresolved rank-2 rows diagnosed as single-generator/regulator
  artifacts; corrected values 15x1/1 and 2x4/4; all true_negatives matching excess 0.
- Status: pilot/forced calibration only; full Sel_3 sweep open.
