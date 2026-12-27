# Torsor Consolidation — 17 Rank-2 Positives (2026-12-27)

Status: read-only reconciliation of existing artifacts; this file is the only new file.
BSD remains OPEN. No `#Sha` cardinality, Sha-finiteness, or analytic claim is made.
Machine-bounded evidence only. All paths below are relative to

`/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/`

unless marked otherwise.

## 0. Artifacts read

- `sha3_cassels_tate_2026-12-27/` (r2_11_630 torsor checks; RESULT.md, torsor_check*.gp/out, jac_check.sage/out)
- `sha3_torsor_r2_11_630_2026-12-27/` (authoritative r2_11_630 torsors)
- `sha3_torsor_r2_124_239_2026-12-27/` (authoritative r2_124_239 torsors)
- `r2_rank2_seven_torsors_2026-12-27/` (7 part-1 E'-side torsors)
- `r2_rank2_eight_torsors_2026-12-27/` (`out/`, `verification.json`, `RESULT.md`, scripts, logs)
- `sha3_rank2_controls_2026-12-27/direct_selmer/` (part-1 side, classes, image check)
- `sha3_rank2_controls_part2_2026-12-27/` and `sha3_rank2_part2_direct_2026-12-27/` (part-2 oracle, side, classes)
- `r2_rank2_part2_positives_2026-12-27/` (part-2 direct Selmer recompute; no torsors)
- `r2_17_curve_manifest.json` / `r2_17_curve_manifest_README.md` (aggregate manifest)
- `sha3_cassels_tate_pairing_2026-12-27/` (CT pairing; 11_630 plus 8 part-1 E'-side controls)
- `r2_11_630_WITNESS_NOTE_2026-12-27.md`, `r2_11_630_theorem_verification.json/.log`,
  `r2_11_630_consistency_2026-12-27.md/.json`, `r2_11_630_cassels_tame_2026-12-27.md/.json`,
  `r2_124_239_torsor_correction_2026-12-27.md`

Flags used in the tables:

- **J** = Jacobian of the cubic checked to be the claimed elliptic curve.
- **L** = local solubility at every place (explicit point/Hensel at S, Hasse–Weil for primes outside S).
- **I** = the two class representatives are independent modulo the rational-point image
  (equivalently span the 2-dimensional Selmer quotient in the recorded Selmer computation).
- "PASS" means supported by an on-disk record (J/L/I recorded in JSON/log); audit re-checks
  are labelled explicitly.

## 1. Headline reconciliation

| Metric | Count |
|---|---:|
| Total rank-2 positives (part 1 + part 2) | 17 (10 + 7) |
| E'-side (`Sha(E')[phihat]`, t = -3) | 13 (8 part-1 + 5 part-2) |
| E-side (`Sha(E)[phi]`, t = +3) | 4 (2 part-1 + 2 part-2) |
| Explicit torsor equations recorded | 15 / 17 |
| Everywhere-locally-soluble per existing artifacts | 14 / 17 |
| Everywhere-locally-soluble after audit p=3 re-check | 15 / 17 |
| No torsor equation at all | 2 / 17 (r2_155_1331, r2_174_1009) |
| E'-side with explicit locally soluble torsors | 13 / 13 (after resolving r2_24_1365) |
| E-side with explicit locally soluble torsors | 1 recorded (r2_124_239) + 1 audit (r2_159_449) |

The manifest's "13 complete / 4 blocked" is stale in two rows:

- `r2_24_1365`: `out/phi_hat_torsors.jsonl` records both quotient-basis torsors with
  `all_ok: true`, Jacobian = E', and local solubility at p=3 via the validated p-adic
  residue tree (no smooth F_3 point exists). The later-written `verification.json`,
  `RESULT.md`, and manifest mark it blocked because that sweep only searched smooth F_p
  points. **Authoritative status: complete.**
- `r2_159_449`: the two cubics are in `verification.json`; Jacobian = E (c4,c6 scaled
  by 9^4,9^6) checks out. The artifact marks p=3 blocked because there is no smooth F_3
  point, but the same validated `localsol.py` p-adic tree finds Q_3 points satisfying
  the Hensel criterion for both cubics (audit re-check, Section 5). **No recorded
  artifact contains those p=3 certificates yet; the remaining gap is re-recording, not
  the existence of local points.**

## 2. Label reconciliation: 7 vs 8 vs 5

### 2.1 Directory-to-label map

| Directory | Labels | Records in `out/` | Notes |
|---|---|---|---|
| `r2_rank2_seven_torsors_2026-12-27/` | 7 part-1 E'-side: `r2_16_546`, `r2_17_1932`, `r2_29_1610`, `r2_29_462`, `r2_38_1638`, `r2_47_1155`, `r2_73_1260` | only `verification.json` + `RESULT.md` (no `out/` dir) | disjoint from the "eight" set |
| `r2_rank2_eight_torsors_2026-12-27/` | 8 targets: `r2_159_449` (part-1 E-side) + the 7 part-2 positives (`r2_155_1331`, `r2_174_1009`, `r2_20_910`, `r2_50_780`, `r2_25_1740`, `r2_52_1980`, `r2_24_1365`) | **7** rows: 5 in `phi_hat_torsors.jsonl`/`phi_hat_selmer.jsonl`/`phi_hat_descent_raw.jsonl` (part-2 E'-side) + 2 in `phi_side_direct_results.jsonl` (part-2 E-side) | `r2_159_449` appears only in `verification.json`; it has no `out/` row |
| `sha3_torsor_r2_11_630_2026-12-27/` | 1 part-1 E'-side: `r2_11_630` | 20 files | outside seven/eight |
| `sha3_torsor_r2_124_239_2026-12-27/` | 1 part-1 E-side: `r2_124_239` | 34 files | outside seven/eight |

Arithmetic of labels: 7 (seven) + 8 (eight) + 1 (`r2_11_630`) + 1 (`r2_124_239`) = 17.
Seven and eight do **not** overlap. The "5" is the five part-2 E'-side labels inside
the eight (`r2_20_910`, `r2_50_780`, `r2_25_1740`, `r2_52_1980`, `r2_24_1365`); the "2"
is the two part-2 E-side direct-Selmer rows (`r2_155_1331`, `r2_174_1009`). The eighth
label of the folder (`r2_159_449`) is part-1, not part-2.

### 2.2 Folder-name / label mismatches

- **`r2_rank2_eight_torsors_2026-12-27/out/` does not contain 8 records; it contains 7**
  (5 E'-side phi-hat torsors + 2 E-side direct-Selmer rows). The eighth label
  `r2_159_449` is only in `verification.json` (hand-built cubics, no `out/` file).
- **`r2_17_curve_manifest_README.md` mislabels `r2_159_449` as part-2** ("3 are E-side
  (phi), part-2"). In the queue artifacts `r2_159_449` is a **part-1** control
  (`sha3_rank2_controls_2026-12-27/oracle.jsonl` and `direct_selmer/sha_side.jsonl`);
  part-2 has only the two E-side positives `r2_155_1331`, `r2_174_1009`.
- `r2_rank2_eight_torsors_2026-12-27/RESULT.md` says "7 + 1 + 4 = 12/17 torsors" —
  it omits the already-landed `r2_11_630` (7 + 1(11_630) + 1(124_239) + 4 = 13 at that
  snapshot). The manifest correctly gives 13 total.
- `r2_rank2_eight_torsors_2026-12-27/verification.json` lists `representatives` for the
  five part-2 E'-side curves as the prime divisors of `a3` (`[2,5,7,13]`, `[2,3,5,13]`,
  `[2,3,5,29]`, `[2,3,5,11]`, `[3,5,7,13]`), not the quotient-basis pair.
  `out/phi_hat_selmer.jsonl` and `out/phi_hat_torsors.jsonl` give the actual quotient
  basis pairs `[13,7]`, `[13,5]`, `[29,5]`, `[11,3]`, `[13,7]`. The manifest's
  `class_reps` copies the four-element prime-divisor lists and `[]` for `r2_24_1365`.
- `r2_rank2_eight_torsors_2026-12-27/SHA256SUMS` covers only `RESULT.md`, the top-level
  `r2_eight_torsors_compute.py`, and `verification.json`; it does not cover any `out/`
  file or `code/` script.
- `r2_rank2_seven_torsors_2026-12-27/` has no `SHA256SUMS`.

## 3. Master inventory — E'-side (13 labels)

Each row is a rank-2 positive with `Sha(E')[phihat]` non-zero (t = -3).

| Label | Part / t | Explicit torsor? | Authoritative path; classes and equations | J / L / I | Duplicated / conflicting artifacts | Exact remaining gaps |
|---|---|---|---|---|---|---|
| `r2_11_630` | 1 / -3 | yes | `sha3_torsor_r2_11_630_2026-12-27/RESULT.md`; `out/family_models.json`, `out/step5_local_nine.json`, `out/step7_selmer_linalg.out`. Classes `[7]=(0,0,0,1,0)`, `[5]=(0,0,1,0,0)` in S=[2,3,5,7,15679]. T7: `7X^3+Y^3+90Z^3-11XYZ=0`; T5: `5X^3+Y^3+126Z^3-11XYZ=0` | J PASS; L PASS (2,3,5,7,11,15679; all 9 classes in `<7,5>` PASS); I PASS (`direct_selmer/r2_11_630_image_check.json`); CT pairing rank 2 in `sha3_cassels_tate_pairing_2026-12-27/` | `sha3_cassels_tate_2026-12-27/` repeats torsor checks and says CT not computed (superseded by `SUPERSEDED_NOTE.md`); `r2_11_630_WITNESS_NOTE`; `r2_11_630_theorem_verification.json`; `r2_11_630_consistency`; `r2_11_630_cassels_tame` is not CT (type mismatch); OUTBOX certificate equation right but verification incomplete; `sha3_torsor_r2_11_630_2026-12-27/SHA256SUMS` flags `code/step3_dict.sage.py` as modified | No torsor gap; `r2_11_630_theorem_verification.json` records Selmer/image checks with `source: embedded (cross-checked: embedded values only)` rather than recomputed; CT only for 3-torsion; #Sha/finiteness/BSD open |
| `r2_16_546` | 1 / -3 | yes | `r2_rank2_seven_torsors_2026-12-27/verification.json` (+ `RESULT.md`). Reps (13,1,42), (7,1,78): `13X^3+Y^3+42Z^3-16XYZ=0`; `7X^3+Y^3+78Z^3-16XYZ=0`; S=2,3,7,13,5323 | J PASS; L PASS at all S; I PASS (quotient basis; CT block rank 2) | Manifest; `sha3_rank2_controls.../sha_classes.jsonl`; no duplicate torsor | See shared note S7 |
| `r2_17_1932` | 1 / -3 | yes | same path. Reps (23,1,84), (7,1,276): `23X^3+Y^3+84Z^3-17XYZ=0`; `7X^3+Y^3+276Z^3-17XYZ=0`; S=2,3,7,23,47251 | J PASS; L PASS; I PASS | Manifest; `sha_classes.jsonl` | See S7 |
| `r2_29_1610` | 1 / -3 | yes | same path. Reps (23,1,70), (7,1,230): `23X^3+Y^3+70Z^3-29XYZ=0`; `7X^3+Y^3+230Z^3-29XYZ=0`; S=2,3,5,7,23,19081 | J PASS; L PASS; I PASS | Manifest; `sha_classes.jsonl` | See S7 |
| `r2_29_462` | 1 / -3 | yes | same path. Reps (11,1,42), (7,1,66): `11X^3+Y^3+42Z^3-29XYZ=0`; `7X^3+Y^3+66Z^3-29XYZ=0`; S=2,3,5,7,11,2383 | J PASS; L PASS; I PASS | Manifest; `sha_classes.jsonl` | See S7 |
| `r2_38_1638` | 1 / -3 | yes | same path. Reps (13,1,126), (3,1,546): `13X^3+Y^3+126Z^3-38XYZ=0`; `3X^3+Y^3+546Z^3-38XYZ=0`; S=2,3,7,13,5323 | J PASS; L PASS; I PASS | Manifest; `sha_classes.jsonl` | See S7 |
| `r2_47_1155` | 1 / -3 | yes | same path. Reps (11,1,105), (7,1,165): `11X^3+Y^3+105Z^3-47XYZ=0`; `7X^3+Y^3+165Z^3-47XYZ=0`; S=2,3,5,7,11,36319 | J PASS; L PASS; I PASS | Manifest; `sha_classes.jsonl` | See S7 |
| `r2_73_1260` | 1 / -3 | yes | same path. Reps (7,1,180), (3,1,420): `7X^3+Y^3+180Z^3-73XYZ=0`; `3X^3+Y^3+420Z^3-73XYZ=0`; S=2,3,5,7,354997 | J PASS; L PASS; I PASS | Manifest; `sha_classes.jsonl` | See S7 |
| `r2_20_910` | 2 / -3 | yes | `r2_rank2_eight_torsors_2026-12-27/out/phi_hat_torsors.jsonl`. Quotient basis 13,7 (`out/phi_hat_selmer.jsonl`). (13,1,70): `13X^3+Y^3+70Z^3-20XYZ=0`; (7,1,130): `7X^3+Y^3+130Z^3-20XYZ=0`; S=2,3,5,7,13,1657 | J PASS; L PASS (smooth mod p + Hensel at all S); I PASS (`phi_hat_selmer` asserts img+reps spans admissible); audit re-evaluated Hensel points | `verification.json`/`RESULT.md`/manifest list four prime-divisor reps `[2,5,7,13]`; manifest copies them; `verification.json` omits quotient-basis label; no `out/` checksum | No torsor gap; no CT pairing computed for part-2; independence inherited from Selmer quotient, not re-checked in torsor script; no SHA256SUMS for `out/` |
| `r2_50_780` | 2 / -3 | yes | same `out/phi_hat_torsors.jsonl`. Quotient basis 13,5. (13,1,60): `13X^3+Y^3+60Z^3-50XYZ=0`; (5,1,156): `5X^3+Y^3+156Z^3-50XYZ=0`; S=2,3,5,13,5197 | J PASS; L PASS; I PASS; audit re-evaluated | `verification.json` four reps `[2,3,5,13]`; manifest copies; no `out/` checksum | Same as `r2_20_910` |
| `r2_25_1740` | 2 / -3 | yes | same `out/phi_hat_torsors.jsonl`. Quotient basis 29,5. (29,1,60): `29X^3+Y^3+60Z^3-25XYZ=0`; (5,1,348): `5X^3+Y^3+348Z^3-25XYZ=0`; S=2,3,5,29,6271 | J PASS; L PASS; I PASS; audit re-evaluated | `verification.json` four reps `[2,3,5,29]`; manifest copies; no `out/` checksum | Same as `r2_20_910` |
| `r2_52_1980` | 2 / -3 | yes | same `out/phi_hat_torsors.jsonl`. Quotient basis 11,3. (11,1,180): `11X^3+Y^3+180Z^3-52XYZ=0`; (3,1,660): `3X^3+Y^3+660Z^3-52XYZ=0`; S=2,3,5,11,21787 | J PASS; L PASS; I PASS; audit re-evaluated | `verification.json` four reps `[2,3,5,11]`; manifest copies; no `out/` checksum | Same as `r2_20_910` |
| `r2_24_1365` | 2 / -3 | yes | same `out/phi_hat_torsors.jsonl`. Quotient basis 13,7. (13,1,105): `13X^3+Y^3+105Z^3-24XYZ=0`; (7,1,195): `7X^3+Y^3+195Z^3-24XYZ=0`; S=3,5,7,13,853 | J PASS; L PASS — 13,5,7,853 smooth; p=3 via `p_adic_tree+Hensel` (rep13 (1,2,5): v3(F)=3, v3(grad)=1; rep7 (1,2,1): v3(F)=4, v3(grad)=1); I PASS; audit re-evaluated the p=3 criteria | **CONFLICT:** `verification.json`, `RESULT.md`, manifest say blocked (no smooth F_3 point). `out/phi_hat_torsors.jsonl` (and its `all_ok: true`) supersedes those summaries. Manifest has `class_reps: []` though `[13,7]` is the quotient basis | No torsor gap after reading `out/phi_hat_torsors.jsonl`; stale summaries need correcting; no smooth F_3 point (p-adic tree only); no CT pairing; no `out/` checksum |

### Shared note S7 — the seven part-1 E'-side torsors

- Authoritative JSON: `r2_rank2_seven_torsors_2026-12-27/verification.json`
  (all seven `all_ok: true`, `all_torsors_ok: true`, `jacobian_ok: true`);
  SHA-256 `a89c4bcf7ce31b93b3d9e46410f8bdbbe1879c26b26ca33928f6fcc86b419d25`.
- Local checks are smooth `F_p` points at every p of S plus the singular-prime test
  `sing ⊂ primes(3*a3*(27*a3-a1^3)) ⊆ S`; points outside S follow by Hasse–Weil.
  Hasse–Weil is a standard argument, not machine-proved.
- Independence: the two reps are the quotient-basis elements selected in
  `sha3_rank2_controls_2026-12-27/direct_selmer/sha_classes.jsonl` (dim admissible 4,
  dim image 2, quotient dim 2; extraction script excludes the image and checks spanning).
  The torsor verify script records the reps and Selmer dims but does not itself re-run a
  rank test. CT pairing `sha3_cassels_tate_pairing_2026-12-27/` records a rank-2 2x2
  block for all eight part-1 E'-side curves (these seven plus `r2_11_630`).
- No `SHA256SUMS` in the seven folder; no separate logs inside it.

### Shared note S8 — the five part-2 E'-side torsors

- Authoritative per-label record: `r2_rank2_eight_torsors_2026-12-27/out/phi_hat_torsors.jsonl`
  (`all_ok: true`; 5 labels), with class selection and independence from
  `out/phi_hat_selmer.jsonl` (each asserts `row_space(img_rows + reps) == admissible_set`).
- The torsor record's `representatives` are the quotient-basis pairs; these differ from
  the four prime-divisor lists in `verification.json`/manifest (see Section 2.2).
- J is checked by exact `j`/`c4`,`c6` comparison against E' via the trivial cubic
  `(1,1,a3)`; L at every S prime is explicit (smooth point + Hensel, except `r2_24_1365`
  at p=3 where the validated p-adic tree supplies the point). No CT pairing was run for
  these five (the pairing folder's raw inputs cover the eight part-1 E'-side curves only).

## 4. Master inventory — E-side (4 labels)

Each row is a rank-2 positive with `Sha(E)[phi]` non-zero (t = +3).

| Label | Part / t | Explicit torsor? | Authoritative path; classes and equations | J / L / I | Duplicated / conflicting artifacts | Exact remaining gaps |
|---|---|---|---|---|---|---|
| `r2_124_239` | 1 / +3 | yes | `sha3_torsor_r2_124_239_2026-12-27/RESULT.md`; `out/step8_certificates.out`, `out/step11_compare.out`, `out/step10_jacobian_all.out`. K-values `-5/7+(3/7)w` (exps [1,1,0,0,0]) and `-8/13-(15/13)w` ([2,0,1,0,0]). C1: `-271453X^3+372X(s^2-st+t^2)+s^3+12s^2t-15st^2+t^3=0`; C2: `-146167X^3+372X(s^2-st+t^2)+5s^3-21s^2t+6st^2+5t^3=0` | J PASS (c4=9^4 c4(E), c6=9^6 c6(E), Δ=9^12 Δ(E); 243/243 cubics); L PASS (2,3,7,13,19,157,239 explicit p-adic, 3 by vF>2vg; all points verified); I PASS (Selmer 81 soluble, image 9; `<I,C1,C2>` = 81; rep1, rep2 not in image) | `r2_124_239_torsor_correction_2026-12-27.md` summary; OUTBOX certificate WITHDRAWN (wrong Jacobian, false mod-p points, insoluble at 7); `direct_selmer/RESULT.md` says "other nine torsor equations open" (stale); manifest | No torsor gap; dictionary is cross-validated, not a written proof; rank/saturation PARI-based; E-side CT pairing (vBF Section 2.2) not implemented/run; no rigorous no-rational-point proof; #Sha/finiteness/BSD open |
| `r2_159_449` | 1 / +3 | partial (cubics recorded; artifact says blocked) | `r2_rank2_eight_torsors_2026-12-27/verification.json` (only source of the cubics). K-values `w` (exps [1,0,0,0]) and `8/7+(5/7)w` (exps [0,1,0,0], n=7; verification records u=-14-21zeta). C1: `-4007556X^3+477Xs^2+s^3-477Xst+3s^2t+477Xt^2-6st^2+t^3=0`; C2: `-572508X^3+477Xs^2+s^3-477Xst-15s^2t+477Xt^2+12st^2+t^3=0` | J PASS (artifact note; audit re-derived c4=4182083600697=9^4*c4(E), c6=-8552420872917448941=9^6*c6(E)); L: artifact has 2,7,19,31,449 smooth; **p=3 audit PASS** (C1 (1,39,33): v3(F)=9, v3(grad)=4; C2 (1,1,2): v3(F)=5, v3(grad)=2; vF>2vg); I PASS per `logs/phi_side_selmer.log` ("stored_part1_crosscheck ... stored_reps_admissible_and_span_quotient: true") | **CONFLICT:** `verification.json`/`RESULT.md`/manifest say blocked and class_reps `[]`; manifest labels it part-2 (it is part-1); no `out/` record; `logs/phi_side_selmer.log` contains the cross-check; no artifact records the p=3 Hensel certificates | Re-record the p=3 points and c4/c6 in a dedicated `out/` file/log; update manifest; add SHA256SUMS; E-side CT not run; derivation/dictionary not written out |
| `r2_155_1331` | 2 / +3 | **no** | No torsor equations anywhere. Classes only: `sha3_rank2_part2_direct_2026-12-27/direct_selmer/phi_side_classes.jsonl` — K-values `-5/19-(21/19)w` (exps [2,1,0,0,0]) and `40/37+(33/37)w` (exps [0,0,1,0,0]); S=2,3,11,19,37,43,61 | J N/A; L N/A; I N/A (no cubic). Classes are recorded as non-trivial/non-image in the direct Selmer file. | `r2_rank2_eight_torsors_2026-12-27/RESULT.md` says "K-values not pre-computed" — stale, `sha3_rank2_part2_direct_2026-12-27` now supplies them; `verification.json` has no reps; `out/phi_side_direct_results.jsonl` is direct Selmer only (`complete: true` does not mean torsor); manifest class_reps `[]`; `torsion_orders [3,3]` (E'(Q)[3]=Z/3) required the part-2 `rank2_sha_side.py` patch | Build the two minus-part cubics from the recorded K-values; verify Jacobian, local solubility at all S primes, and independence modulo image; E-side CT not run |
| `r2_174_1009` | 2 / +3 | **no** | No torsor equations anywhere. Classes only: same `phi_side_classes.jsonl` — K-values `w` (exps [1,0,0,0,0]) and `15/13+(7/13)w` (exps [0,0,1,0,0]); S=3,7,13,79,1009 | J N/A; L N/A; I N/A (no cubic). Classes recorded as non-trivial/non-image. | `r2_rank2_eight_torsors_2026-12-27/RESULT.md` says K-values missing and p=3 degenerate — K-values now exist; `verification.json` no reps; `out/phi_side_direct_results.jsonl` direct Selmer only; manifest class_reps `[]` | Build cubics; a1=174≡0 mod3 makes the Hesse model degenerate at 3, so expect to need the p-adic-tree fallback; verify Jacobian, all-place solubility, independence; E-side CT not run |

## 5. Audit re-checks performed for this consolidation (read-only)

No existing files were changed. Checks used the existing validated
`sha3_torsor_r2_124_239_2026-12-27/code/localsol.py` and `cubic_invariants.py`.

1. **`r2_24_1365` p=3**: `out/phi_hat_torsors.jsonl` records
   - class 13: point (1,2,5), v3(F)=3, v3(grad)=1 (3 > 2*1);
   - class 7: point (1,2,1), v3(F)=4, v3(grad)=1 (4 > 2*1).
   Re-evaluated independently from the recorded coefficients; both satisfy the
   multivariable Hensel criterion. Therefore the p=3 "blocked" status in
   `verification.json`/`RESULT.md`/manifest is stale; all five part-2 E'-side
   curves are locally soluble everywhere.

2. **`r2_159_449` p=3**: the recorded cubics C1/C2 (Section 4) are singular mod 3
   (no smooth F_3 point), but the p-adic residue tree (`localsol.search`) returns
   - C1: point (1,39,33), v3(F)=9, v3(grad)=4 (9 > 8);
   - C2: point (1,1,2), v3(F)=5, v3(grad)=2 (5 > 4).
   Exact re-evaluation confirms. Other S primes have the smooth points already in
   `verification.json` (2,7,19,31,449); the cubic discriminants factor over
   `{2,3,7,19,31,449}`, all inside S, so primes outside S are covered by
   Hasse–Weil. Thus both cubics are everywhere locally soluble.

3. The quotes/classes for the five part-2 E'-side torsors were re-derived arithmetically
   from the recorded coefficients and points (all satisfy `v(F) > 2*v(grad)` or smooth
   reduction). For `r2_159_449`, c4/c6 ratios to E are exactly 9^4 and 9^6.

## 6. Conflicts, stale claims, and superseded material

1. **`r2_rank2_eight_torsors_2026-12-27/verification.json` vs
   `out/phi_hat_torsors.jsonl`** — same folder, contradictory for `r2_24_1365`:
   blocked vs `all_ok: true`. The `out/` record was produced by `code/phi_hat_torsors.py`
   with the p-adic fallback; the later `r2_eight_torsors_compute.py` / `verification.json`
   used only a smooth-`F_p` search and overwrote the summary. Treat the `out/` torsor
   record as authoritative for the torsor existence question.
2. **`r2_rank2_eight_torsors_2026-12-27/RESULT.md` vs
   `out/phi_side_direct_results.jsonl`** — the latter marks `r2_155_1331` and
   `r2_174_1009` `complete: true`, but that is the direct Selmer computation only; it
   does not construct torsors. The RESULT's torsor-blocked statement for those two is
   correct, though its reason ("K-values not pre-computed") is now stale because
   `sha3_rank2_part2_direct_2026-12-27/direct_selmer/phi_side_classes.jsonl` supplies them.
3. **`r2_17_curve_manifest_README.md`** — (a) calls `r2_159_449` part-2; it is part-1;
   (b) says 3 E-side part-2 controls; there are 2; (c) lists five part-2 E'-side
   `class_reps` as four prime divisors rather than the quotient basis; (d) lists
   `r2_24_1365` as blocked and `class_reps: []`; (e) says 13 complete/4 blocked, which
   is stale by the two rows above.
4. **`sha3_rank2_controls_2026-12-27/direct_selmer/RESULT.md`** — says "for the other
   nine curves, explicit torsor equations remain open"; stale after
   `r2_rank2_seven_torsors_2026-12-27/` (7 curves) and
   `sha3_torsor_r2_124_239_2026-12-27/` landed.
5. **`sha3_rank2_controls_2026-12-27/direct_selmer/torsor_conversion_attempt.json`** —
   records `torsor_status: not_constructed` for all ten part-1 curves; superseded by
   the torsor folders.
6. **`sha3_cassels_tate_2026-12-27/RESULT.md`** — says CT pairing "NOT COMPUTED";
   `SUPERSEDED_NOTE.md` and `sha3_cassels_tate_pairing_2026-12-27/RESULT.md` supersede
   this for `r2_11_630` (matrix alternating rank 2; classes 7 and 5 pair non-trivially).
7. **`r2_11_630_cassels_tame_2026-12-27.md`** — explicitly not a Cassels–Tate pairing
   (type mismatch: both inputs are `Sel^phihat(E')`); must not be cited as CT.
8. **OUTBOX certificates** — `torsor_certificate_r2_124_239.md` is wrong and withdrawn
   (wrong Jacobian, false mod-p points, not locally soluble at 7). The 11_630 OUTBOX
   certificate has the correct class-7 equation but incomplete verification.
9. **Integrity** — `sha3_torsor_r2_11_630_2026-12-27/SHA256SUMS` fails on
   `code/step3_dict.sage.py` (working-tree modification; listed in `git status`);
   `seven` has no SHA256SUMS; `eight/SHA256SUMS` covers only 3 top-level files and no
   `out/` or `code/` files.
10. **`r2_rank2_part2_positives_2026-12-27/`** — recomputes direct Selmer for the seven
    part-2 positives only (7/7 complete, dims match); no torsors.

## 7. SHA-256 provenance (authoritative sources)

All relative to `/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/`.

| Artifact | SHA-256 |
|---|---|
| `sha3_cassels_tate_2026-12-27/RESULT.md` | `82a3fffb9222ba24d3cb71b452ab8dcdd3d8f3e329f46014a92549acf07e5bbf` |
| `sha3_cassels_tate_2026-12-27/SHA256SUMS` | `391ca57b7aa7fc64f9225c2fc0e196bc75eb68c3dc2852b2baf6f62707b61ea6` |
| `sha3_cassels_tate_pairing_2026-12-27/RESULT.md` | `9b8c5a47bdb785e41170dcedb9255562a5ece8d3e67ea2b4d7a1236e19e8a73c` |
| `sha3_torsor_r2_11_630_2026-12-27/RESULT.md` | `084a9769412808dd4eeb534bd132f75b1e9b495e690b2ab9eb0de8d59f7210c5` |
| `sha3_torsor_r2_11_630_2026-12-27/out/family_models.json` | `90efa898f18f9073381cfc73e11844e1117b8d082052118114047f183f866424` |
| `sha3_torsor_r2_11_630_2026-12-27/out/step5_local_nine.json` | `0451145bf048fe11f4d3ad0d856bb65819d23d5322a47fe813bcdcf1ae052da0` |
| `sha3_torsor_r2_11_630_2026-12-27/out/step7_selmer_linalg.out` | `1533195dba68b21926dd084939563f20e6e9e6d5f70ad8dfe4cee9cc809c57d5` |
| `sha3_torsor_r2_124_239_2026-12-27/RESULT.md` | `ac59e382575d05e6a53c409a3121ca96160a997311b50c26eb317859dc5cc0c7` |
| `sha3_torsor_r2_124_239_2026-12-27/out/step8_certificates.out` | `da2d68cf60d91a4e178019ed34f900d4fa36af9c9b6381a6b282e6b4db6572d3` |
| `sha3_torsor_r2_124_239_2026-12-27/out/step11_compare.out` | `f373f50ed83646f081d966395f5b0787c3f0c191dbf3e995fcdfeb12d54280a3` |
| `r2_rank2_seven_torsors_2026-12-27/verification.json` | `a89c4bcf7ce31b93b3d9e46410f8bdbbe1879c26b26ca33928f6fcc86b419d25` |
| `r2_rank2_seven_torsors_2026-12-27/RESULT.md` | `19e7bd87a68b682fc1f215ad4cdffdccc79637f562cb5021ad2e3474057a94d9` |
| `r2_rank2_eight_torsors_2026-12-27/out/phi_hat_torsors.jsonl` | `395f7e01a25a5178de376dc89db08bc9ab9063cb54293a22af3db7bde8fecb28` |
| `r2_rank2_eight_torsors_2026-12-27/out/phi_hat_selmer.jsonl` | `61b6de199f42650354d93d733c2b27488746f43f9046206917d58aaf766ae126` |
| `r2_rank2_eight_torsors_2026-12-27/out/phi_side_direct_results.jsonl` | `430fd0e670339f9175eabbd754851deb55787279c9863093bcdaf5d6ecc1386a` |
| `r2_rank2_eight_torsors_2026-12-27/verification.json` | `76e68195eeeb6a4d3949a68f47d8e11049ca66c30e982eb85ea78546c72bdd89` |
| `r2_rank2_eight_torsors_2026-12-27/RESULT.md` | `36aea104880b5037cfb7c1c0285096b5cbbbc21fd4a39f02c6e501076bb4acb1` |
| `r2_17_curve_manifest.json` | `c8300390b76f657cffd8e0e1713a6a3d9e6a2ae10fc8dcb4b1696c8ea756b4c5` |
| `r2_11_630_theorem_verification.json` | `ff1133d2c25b30b4eb11946e68a42b9d6c37e205c811af7d8418cff2a56b92cd` |
| `sha3_rank2_controls_2026-12-27/direct_selmer/sha_side.jsonl` | `06d7357d722921652398f16c2a0b988abc400700c531c909af9b8d391653af6d` |
| `sha3_rank2_controls_2026-12-27/direct_selmer/sha_classes.jsonl` | `28edf4dfd34c15963b127d7a81ad4be3429f4d7c853531e83f207697e773a8eb` |
| `sha3_rank2_controls_2026-12-27/direct_selmer/phi_side_classes.jsonl` | `f972edf6f38ac49f2e01558f2e834096eaf1ad8332697f1c38d07b8939fcc400` |
| `sha3_rank2_controls_2026-12-27/direct_selmer/r2_11_630_image_check.json` | `e36891e5444665142201c36238565dac0f30eecad3aafc21889728c47a1e4a01` |
| `sha3_rank2_part2_direct_2026-12-27/direct_selmer/sha_side.jsonl` | `6c3e127aaf5c5505fab8d08433ae17182eff62058db09d2630af33cffa067405` |
| `sha3_rank2_part2_direct_2026-12-27/direct_selmer/sha_classes.jsonl` | `1aef35e63d148a9aff815e2f7393a4f95aaddc01b50e7c0b3ada4ad7c904b51c` |
| `sha3_rank2_part2_direct_2026-12-27/direct_selmer/phi_side_classes.jsonl` | `03c3c07cea6479cf98cce76d58db4060d8f628ce63ee14a6c08802326606c965` |

Embedded digests:

- `r2_rank2_seven_torsors_2026-12-27/verification.json` digest:
  `c26215dad7b9e7a041c7bffee7a3fec1368024de958fdd4a5790bd109a3bce82` (all_ok true).
- `r2_rank2_eight_torsors_2026-12-27/out/phi_hat_torsors.jsonl` digest:
  `330c2aa6c82cf62873fbe27dbdeabf97a4b2973ea5e182490969153c633e6882` (all_ok true).
- `r2_rank2_eight_torsors_2026-12-27/out/phi_hat_selmer.jsonl` digest:
  `eeee8a28d87336e1595d5dcd5bbaa1297a4f29189b0c7a6ba7604ab362aa36af`.
- `r2_rank2_eight_torsors_2026-12-27/verification.json` digest:
  `bb2a860bb58647a57db10a462eed6ee49a7bfdbf0fa2e3c0f4af6c5cbbc96c26` (all_ok false — stale as documented above).

## 8. Consolidated remaining gaps

### 8.1 Per-label torsor gaps

- **No torsor equations at all:** `r2_155_1331`, `r2_174_1009`. Both have recorded
  minus-part K-values (from `sha3_rank2_part2_direct_2026-12-27/direct_selmer/phi_side_classes.jsonl`),
  Selmer dimensions `(dim Sel^phi, dim Sel^phihat) = (4,1)`, and side `Sha(E)[phi]`;
  the next step is building the two cubics and checking Jacobian, local solubility at
  every S prime, and independence. `r2_174_1009` has `a1=174 ≡ 0 mod 3`, so expect
  the Hesse model to be degenerate at 3 and require the p-adic-tree fallback.
- **Torsor equations recorded, local solubility at p=3 only in audit re-check:**
  `r2_159_449`. Needs a dedicated output record/log for the p=3 Hensel points and an
  updated status/manifest; also no `out/` checksum exists.
- **Complete after resolving the stale summary:** `r2_24_1365` (and the other four
  part-2 E'-side curves). Needs the manifest/RESULT/verification status corrected to
  match `out/phi_hat_torsors.jsonl`.
- **Complete:** `r2_11_630`, the seven part-1 E'-side curves, `r2_124_239`.

### 8.2 Cross-cutting gaps

1. **Independence provenance:** for the seven and part-2 E'-side curves, independence
   is inherited from the quotient-basis selection in the Selmer extraction scripts and
   is checked by those scripts (spanning/quotient assertions), but the torsor scripts
   themselves do not re-run an independence test. Only `r2_11_630` has a dedicated
   image check (`r2_11_630_image_check.json`).
2. **Cassels–Tate pairing:** computed only for `r2_11_630` and the eight part-1
   E'-side controls (`sha3_cassels_tate_pairing_2026-12-27/`, 3-torsion only). Not
   computed for the five part-2 E'-side curves; the E-side (`Sha(E)[phi]`) pairing
   (van Beek–Fisher Section 2.2, μ3 case) is not implemented/run. No CT value is needed
   for the pairing-free `Sha[3] != 0` claim.
3. **Verification-from-inputs:** the `r2_11_630_theorem_verification.json` Selmer/image
   checks are recorded with `source: embedded (cross-checked: embedded values only)`.
   The action plan's item A4 (recompute from inputs) is still open. `r2_159_449` has
   no analogous verifier output.
4. **Artifacts/integrity:** `sha3_torsor_r2_11_630_2026-12-27/SHA256SUMS` mismatch on
   `code/step3_dict.sage.py`; `seven` has no checksum file; `eight` checksums exclude
   `out/` and `code/`; the manifest's duplicate status entries conflict with the
   `out/phi_hat_torsors.jsonl` record.
5. **Global limits:** Hasse–Weil and smooth-reduction arguments at primes outside S
   are standard but not machine-proved; no rigorous proof that any listed torsor has
   no rational point (nontriviality of the Selmer classes modulo the rational-point
   image is the basis for `Sha != 0`); Sha finiteness, exact `#Sha`, and BSD remain open.

## UPDATE 2026-12-27 (post-report)

- `r2_155_1331` and `r2_174_1009` now have explicit locally soluble torsors in `sha3_torsor_r2_155_1331_2026-12-27/` and `sha3_torsor_r2_174_1009_2026-12-27/`.
- `r2_159_449` is re-recorded and PASS in `sha3_torsor_r2_159_449_2026-12-27/`.
- Therefore all 17 rank-2 positives have explicit torsor coverage (13 E'-side + 4 E-side).
- Checksums updated in the affected folders; old blocked flags in `r2_rank2_eight_torsors` are superseded.
