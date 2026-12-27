# Unified direct-Selmer / Sha-side / explicit-class table for the 17 rank-2 positives (10 part-1 + 7 part-2)

Date: 2026-12-27. Status: additive, machine-bounded, internal evidence. BSD remains OPEN.
The rank-2 oracle that selected these controls (analytic Sha) is BSD-conditional; analytic Sha is not
used in any conclusion below. No claim of Sha finiteness or of `#Sha` cardinality. No existing evidence
file was modified; all new outputs are in this folder
(`research/cqrf/problems/millennium/evidence/r2_rank2_part2_positives_2026-12-27/`).

## Headline

All 17 rank-2 unforced positives now have, from direct computation:

- direct Selmer dimensions (verified against the stored blind descent; recomputed for the 7 part-2 curves);
- the Sha side and point-image dimensions of `E'(Q)/phi E(Q)` and `E(Q)/phihat E'(Q)`;
- two explicit nontrivial Selmer/cohomology class representatives, verified admissible/outside the
  rational image and independent modulo the rational image (and spanning the full quotient);
- a per-row source hash tying the row to its source records and source-file SHA-256 values.

Counts: 17/17 rows complete, 0 blockers.

| item | count |
|---|---:|
| rows / labels | 17 (10 part 1 + 7 part 2) |
| rank | 2 on all 17 |
| direct dims `(dim Sel^phi, dim Sel^phihat)` | `(1,4)`: 13; `(4,1)`: 4 |
| image dims `(dim E'(Q)/phiE(Q), dim E(Q)/phihatE'(Q))` | `(1,2)`: 13; `(2,1)`: 4 |
| Sha dims `(dim Sha(E)[phi], dim Sha(E')[phihat])` | `(0,2)`: 13; `(2,0)`: 4 |
| nonzero side | `Sha(E')[3]`: 13; `Sha(E)[3]`: 4 |
| excess | 2 on all 17 |
| explicit class representatives | 17/17 (2 reps each, 34 reps total) |
| class independence mod rational image verified | 17/17 |
| part-2 recomputation matches existing artifacts | 7/7 (direct, Sha side, classes) |

The 7 part-2 positives: 5 on the `E'` side at `t = -3` (`r2_20_910`, `r2_24_1365`, `r2_25_1740`,
`r2_50_780`, `r2_52_1980`) and 2 on the `E` side at `t = +3` (`r2_155_1331`, `r2_174_1009`).

## Unified 17/17 table

| # | Label | Part | Model [a1,0,a3,0,0] | Rank | S | Direct dims (phi, phihat) | Image dims (phi, phihat) | Sha dims (Sha(E)[phi], Sha(E')[phihat]) | Side | Class reps / status | Source hash (sha256) |
|---:|---|---:|---|---:|---|---:|---:|---:|---|---|---|
| 1 | `r2_11_630` | 1 | `[11, 0, 630, 0, 0]` | 2 | {2, 3, 5, 7, 15679} | (1, 4) | (1, 2) | (0, 2) | `Sha(E')[3]` | explicit Q(S,3) classes: 7^{[0,0,0,1,0]}, 5^{[0,0,1,0,0]}; 2 reps, verified outside and independent mod rational image | `e9c13acf7d611079a4be7df0fb0d55348bc86bc6f6bf2929b276a9e44eee467e` |
| 2 | `r2_124_239` | 1 | `[124, 0, 239, 0, 0]` | 2 | {3, 7, 13, 19, 157, 239} | (4, 1) | (2, 1) | (2, 0) | `Sha(E)[3]` | explicit minus-part K(S,3) classes: (-5/7+3/7w)^{[1,1,0,0,0]}, (-8/13-15/13w)^{[2,0,1,0,0]}; 2 reps, verified outside and independent mod rational image | `2029c519d415079ed1ae48dc2add8fa3c0a78bed6dec9cd48a63b045751cf096` |
| 3 | `r2_159_449` | 1 | `[159, 0, 449, 0, 0]` | 2 | {2, 3, 7, 19, 31, 449} | (4, 1) | (2, 1) | (2, 0) | `Sha(E)[3]` | explicit minus-part K(S,3) classes: (w)^{[1,0,0,0]}, (8/7+5/7w)^{[0,1,0,0]}; 2 reps, verified outside and independent mod rational image | `3bfae96b93da8c749f665585cc31c740ff817c9ef94326032c097f2711c973c5` |
| 4 | `r2_16_546` | 1 | `[16, 0, 546, 0, 0]` | 2 | {2, 3, 7, 13, 5323} | (1, 4) | (1, 2) | (0, 2) | `Sha(E')[3]` | explicit Q(S,3) classes: 13^{[0,0,0,1,0]}, 7^{[0,0,1,0,0]}; 2 reps, verified outside and independent mod rational image | `1e8ac4b3453acb6ca7aca1b8dd723f3ca06fc04224888ce6b1992568ca1b3bae` |
| 5 | `r2_17_1932` | 1 | `[17, 0, 1932, 0, 0]` | 2 | {2, 3, 7, 23, 47251} | (1, 4) | (1, 2) | (0, 2) | `Sha(E')[3]` | explicit Q(S,3) classes: 23^{[0,0,0,1,0]}, 7^{[0,0,1,0,0]}; 2 reps, verified outside and independent mod rational image | `60b03863bbc66bdc0449efebabb2a0f803832c2ad939735defbbe06b41807811` |
| 6 | `r2_29_1610` | 1 | `[29, 0, 1610, 0, 0]` | 2 | {2, 3, 5, 7, 23, 19081} | (1, 4) | (1, 2) | (0, 2) | `Sha(E')[3]` | explicit Q(S,3) classes: 23^{[0,0,0,0,1,0]}, 7^{[0,0,0,1,0,0]}; 2 reps, verified outside and independent mod rational image | `831aef95761147850d2a4f25569905925d5e50bcc079357741f436f9b6f232ad` |
| 7 | `r2_29_462` | 1 | `[29, 0, 462, 0, 0]` | 2 | {2, 3, 5, 7, 11, 2383} | (1, 4) | (1, 2) | (0, 2) | `Sha(E')[3]` | explicit Q(S,3) classes: 11^{[0,0,0,0,1,0]}, 7^{[0,0,0,1,0,0]}; 2 reps, verified outside and independent mod rational image | `42f33a7c6cf4921cfca8d48544d1adb91482517a9752c3bf449dbc47c102a91e` |
| 8 | `r2_38_1638` | 1 | `[38, 0, 1638, 0, 0]` | 2 | {2, 3, 7, 13, 5323} | (1, 4) | (1, 2) | (0, 2) | `Sha(E')[3]` | explicit Q(S,3) classes: 13^{[0,0,0,1,0]}, 3^{[0,1,0,0,0]}; 2 reps, verified outside and independent mod rational image | `04a23a50ec57057ae08f17e78f4220807695166cced92d835dee62b0b101508a` |
| 9 | `r2_47_1155` | 1 | `[47, 0, 1155, 0, 0]` | 2 | {2, 3, 5, 7, 11, 36319} | (1, 4) | (1, 2) | (0, 2) | `Sha(E')[3]` | explicit Q(S,3) classes: 11^{[0,0,0,0,1,0]}, 7^{[0,0,0,1,0,0]}; 2 reps, verified outside and independent mod rational image | `3cb0cda7b2f4b6561c1af55fa1b8c48366dd4fefba930f86e4f7a95a72191277` |
| 10 | `r2_73_1260` | 1 | `[73, 0, 1260, 0, 0]` | 2 | {2, 3, 5, 7, 354997} | (1, 4) | (1, 2) | (0, 2) | `Sha(E')[3]` | explicit Q(S,3) classes: 7^{[0,0,0,1,0]}, 3^{[0,1,0,0,0]}; 2 reps, verified outside and independent mod rational image | `117f3071b4aef5f5987b3cda405417e16d9ee1f3c53b0f5c89e10650a2760bd9` |
| 11 | `r2_155_1331` | 2 | `[155, 0, 1331, 0, 0]` | 2 | {2, 3, 11, 19, 37, 43, 61} | (4, 1) | (2, 1) | (2, 0) | `Sha(E)[3]` | explicit minus-part K(S,3) classes: (-5/19-21/19w)^{[2,1,0,0,0]}, (40/37+33/37w)^{[0,0,1,0,0]}; 2 reps, verified outside and independent mod rational image | `ac9e36e70f401dd9492e2d461c59f201e8359e8ee127e7213d4ffba7600ba8cf` |
| 12 | `r2_174_1009` | 2 | `[174, 0, 1009, 0, 0]` | 2 | {3, 7, 13, 79, 1009} | (4, 1) | (2, 1) | (2, 0) | `Sha(E)[3]` | explicit minus-part K(S,3) classes: (w)^{[1,0,0,0,0]}, (15/13+7/13w)^{[0,0,1,0,0]}; 2 reps, verified outside and independent mod rational image | `67b060cd381566bf8fa53576065ab23ab0c7ccd5502398b1324b9c88d91a1b92` |
| 13 | `r2_20_910` | 2 | `[20, 0, 910, 0, 0]` | 2 | {2, 3, 5, 7, 13, 1657} | (1, 4) | (1, 2) | (0, 2) | `Sha(E')[3]` | explicit Q(S,3) classes: 13^{[0,0,0,0,1,0]}, 7^{[0,0,0,1,0,0]}; 2 reps, verified outside and independent mod rational image | `c16c23cc444d16d16bb09dee68d23a65863e27567295e08a0783b4c3cb72fb15` |
| 14 | `r2_24_1365` | 2 | `[24, 0, 1365, 0, 0]` | 2 | {3, 5, 7, 13, 853} | (1, 4) | (1, 2) | (0, 2) | `Sha(E')[3]` | explicit Q(S,3) classes: 13^{[0,0,0,1,0]}, 7^{[0,0,1,0,0]}; 2 reps, verified outside and independent mod rational image | `c35210842ac1e14bbbbb3a87e69d72a3f0d0551ba3d4455217fe5bb4e5e7c7b9` |
| 15 | `r2_25_1740` | 2 | `[25, 0, 1740, 0, 0]` | 2 | {2, 3, 5, 29, 6271} | (1, 4) | (1, 2) | (0, 2) | `Sha(E')[3]` | explicit Q(S,3) classes: 29^{[0,0,0,1,0]}, 5^{[0,0,1,0,0]}; 2 reps, verified outside and independent mod rational image | `b4462ab2ee37e1b34d44a2c0b1045bf7da67b61d71ca6f3b19016c32b1c8024c` |
| 16 | `r2_50_780` | 2 | `[50, 0, 780, 0, 0]` | 2 | {2, 3, 5, 13, 5197} | (1, 4) | (1, 2) | (0, 2) | `Sha(E')[3]` | explicit Q(S,3) classes: 13^{[0,0,0,1,0]}, 5^{[0,0,1,0,0]}; 2 reps, verified outside and independent mod rational image | `ed4a89eef18953316dccc01295089ab644a032de70cb623a4ae78278ad80e2c1` |
| 17 | `r2_52_1980` | 2 | `[52, 0, 1980, 0, 0]` | 2 | {2, 3, 5, 11, 21787} | (1, 4) | (1, 2) | (0, 2) | `Sha(E')[3]` | explicit Q(S,3) classes: 11^{[0,0,0,1,0]}, 3^{[0,1,0,0,0]}; 2 reps, verified outside and independent mod rational image | `b51b33e4a87ef3147b5f5a77fb43aa4625ac40fd8148479f4cc77f362106a603` |

### Table notes

- **Direct dims** `(phi, phihat)`: `(dim Sel^phi, dim Sel^phihat)` from the direct Selmer script
  (`sel_phi_direct.py`, frozen at SHA-256 `b936ae91c3514d7c49724ea8e3e6282260401f6ca4f38b15138499bedb2736ae`).
- **Image dims** `(phi, phihat)`: `(dim E'(Q)/phi E(Q), dim E(Q)/phihat E'(Q))`.
- **Sha dims** `(Sha(E)[phi], Sha(E')[phihat]) = direct - image`. On every row one entry is 2 and the
  other is 0; the "Side" column names the nonzero group. (The F_3-dimension 2 quotient is the displayed
  part; no `#Sha` cardinality or finiteness claim is made.)
- **Class reps**: exponents are in square brackets.
  - For `Sha(E')[3]` rows: classes in `Q(S,3)`, exponent order = `S` in the listed order; the scalar is
    `x_numerator` (the rational representative `prod S_i^{e_i}`).
  - For `Sha(E)[3]` rows: classes in the minus part of `K(S,3)`, `K = Q(zeta_3)`, as `a + b*w`
    (`w = zeta_3`, `w^2 + w + 1 = 0`); exponent order = `[w, pi_p/conj for p in S with p = 1 mod 3]`
    (the exact basis per curve is recorded in `verification.json` -> `rows[i].class_basis`).
  - The status "verified outside and independent mod rational image" means: the representative is
    admissible (all local conditions), is not in the rational point image, the two representatives are
    independent modulo that image, and the image together with the two representatives spans the whole
    admissible / Selmer space (full Sha quotient of dimension 2).
- **Source hash** `(sha256)`: SHA-256 of the canonical JSON of the row's `source_bundle` in
  `verification.json` (direct record without the per-run `seconds` field, the Sha-side record, the class
  record, the class-verification record, and the SHA-256 of every source file listed for the row). Full
  per-file hashes are in `verification.json` -> `source_files`; each row can be re-hashed from
  `verification.json` alone.
- Curves with the same `a1`/`a3` form `[a1, 0, a3, 0, 0]` (Tate form `y^2 + a1 x y + a3 y = x^3`);
  `rank = 2` is from the verified controls (see caveat for `r2_155_1331`).

## What was done for the 7 part-2 positives (this folder)

1. **Direct Selmer dimensions — verified and recomputed.** Re-ran the frozen `sel_phi_direct.py` on
   `inputs/part2_7.tsv` (SHA-256 `248bb587...`, identical to the part-2 candidates rows) writing
   `direct_selmer/results.jsonl` (`direct_recompute.log`). All 7 records have `complete: true`,
   `global_alpha_norms_are_cubes: true`, `excess_direct = 2`; dimensions are (1,4) for the five
   `t = -3` curves and (4,1) for `r2_155_1331`, `r2_174_1009`. They match:
   - the blind-descent dims in `sha3_rank2_controls_part2_2026-12-27/results.jsonl` (7/7);
   - the existing direct records in `sha3_rank2_part2_direct_2026-12-27/direct_selmer/results.jsonl`
     (7/7; the files differ only in the per-run `seconds` field; normalized records equal);
   - the two `E`-side direct rows in `r2_rank2_eight_torsors_2026-12-27/out/phi_side_direct_results.jsonl`
     (2/2, and the 5 `E'`-side rows in `sha3_rank2_part2_direct_2026-12-27` match the dims from
     `r2_rank2_eight_torsors_2026-12-27/out/phi_hat_selmer.jsonl`).

2. **Sha side and image dimensions — verified and recomputed.** Re-ran an adapted copy of the part-2
   patched `rank2_sha_side.py` (`scripts/rank2_sha_side_verify.py`; saturated bases via PARI
   `ellsaturation`/`ellrank`, the two Kummer maps). It reproduces `direct_selmer/sha_side.jsonl`
   byte-identically (`sha256 6c3e127aaf5c5505fab8d08433ae17182eff62058db09d2630af33cffa067405`, equal to
   the existing part-2 file). On every curve `dim image(E'/phiE) + dim image(E/phihat E') = rank + 1 = 3`,
   and `sha dims = direct - image` gives exactly one nonzero side of dimension 2.

3. **Explicit class representatives and independence modulo the rational image.**
   - **Five `E'`-side curves** (`r2_20_910`, `r2_24_1365`, `r2_25_1740`, `r2_50_780`, `r2_52_1980`):
     re-ran the copy of `extract_rank2_selmer_classes.py` (`scripts/extract_rank2_selmer_classes_verify.py`);
     output is byte-identical to `sha3_rank2_part2_direct_2026-12-27/direct_selmer/sha_classes.jsonl`
     (`sha256 1aef35e63d148a9aff815e2f7393a4f95aaddc01b50e7c0b3ada4ad7c904b51c`). Each admissibility set
     has 81 classes (dim 4), the rational image span has 9 elements (dim 2); the two recorded
     representatives are admissible, outside the image, independent modulo the image, and
     `span(image, reps)` equals the full 81-element admissible set
     (`verify/selmer_classes_verified.jsonl`, 5/5 `ok: true`).
   - **Two `E`-side curves** (`r2_155_1331`, `r2_174_1009`): re-ran the copy of
     `extract_rank2_phi_classes.py` (`scripts/extract_rank2_phi_classes_verify.py`); output is
     byte-identical to `sha3_rank2_part2_direct_2026-12-27/direct_selmer/phi_side_classes.jsonl`
     (`sha256 03c3c07cea6479cf98cce76d58db4060d8f628ce63ee14a6c08802326606c965`). Independent re-check
     (`verify/phi_side_classes_verified.jsonl`, 2/2 `ok: true`) recomputed the local conditions and the
     Selmer basis (dim 4), and re-checked the two representatives against the **full** rational image on
     `E'` (including the `E'(Q)[3]` torsion generator when present): each rep satisfies all local
     conditions, satisfies the recorded exponent/K-value equality, is non-trivial mod cubes, is outside
     the full rational image, the two are independent modulo that image, and they span the full
     dimension-2 Sha quotient.

4. **Part-1 (10 controls) — values read from existing evidence, classes independently re-checked.**
   All part-1 direct dimensions, Sha sides and classes come from
   `sha3_rank2_controls_2026-12-27/direct_selmer/` (results, sha_side, sha_classes, phi_side_classes).
   With the same class-verification scripts, all 8 `E'`-side and both `E`-side class pairs were
   re-checked here (`verify/part1_selmer_classes_verified.jsonl` 8/8 `ok`, `verify/part1_phi_side_classes_verified.jsonl`
   2/2 `ok`). All data files match their recorded SHA-256 values.

## Findings / deviations

- **`r2_155_1331` has nontrivial torsion on both sides** (`torsion_orders = [3,3]`; oracle `tors_E = 3,
  tors_Ep = 3`). Its `phi`-side rational point image from the free `E'` generators alone has dimension 1,
  while the full image including the `E'(Q)[3]` generator `(2068, 5324)` has dimension 2, matching the
  part-2 `rank2_sha_side.py` deviation (recorded in `sha3_rank2_part2_direct_2026-12-27/RESULT.md`).
  The class verification here uses the full image: both recorded `K(S,3)` representatives remain outside
  the full image and independent modulo it. (`r2_174_1009` has `E'(Q)[3]` trivial; free = full = 2.)
- The folder `sha3_rank2_part2_direct_2026-12-27/` was created concurrently during this task; this
  folder treats it as source evidence and reproduces its substantive records (direct normalized, Sha side
  and both class files byte-identical to this folder's recomputations).
- Provenance note: `sha3_rank2_controls_2026-12-27/direct_selmer/SHA256SUMS` has a stale entry for
  `RESULT.md` only (recorded `90dfdbe6...`, current `22bba165...`; file mtime 17:26 vs sums 14:21); all
  data files (`results.jsonl`, `sha_side.jsonl`, `sha_classes.jsonl`, `phi_side_classes.jsonl`,
  `controls.tsv`) match their recorded hashes. All `sha3_rank2_part2_direct_2026-12-27` SHA256SUMS entries
  (35/35) verify.

## Blockers and limits

- **Blockers: none.** All 7 part-2 curves and all 17 unified rows are complete; no unresolved dimension,
  side, class or independence check.
- **`r2_155_1331` rank certificate**: its rank is certified in the part-2 control run by PARI `ellrank`
  matching lower and upper bounds (mwrank stalled); the direct-Selmer/Sha-side result is conditional on
  rank exactly 2 (it is consistent with rank 2: two independent saturated generators and image dims
  summing to `rank + 1 = 3`).
- **BSD remains OPEN**; the oracle that selected the 17 labels is BSD-conditional. "dim 2" is an
  F_3-dimension of the displayed 3-isogeny Selmer quotient; via the exact sequences in the part-1
  evidence it forces the displayed 3-torsion group's F_3-dimension to be 2. No `#Sha` cardinality or
  finiteness claim.
- The direct Selmer script shares PARI with the blind descent for number-field arithmetic; it is a second
  implementation of the Selmer logic, not independent of PARI. Local completeness rests on the local Tate
  duality sum checks recorded in the direct records (`duality_sum_ok` true at every `p in S`).
- Explicit class representatives are cohomology classes (in `Q(S,3)` or the minus part of `K(S,3)`), not
  genus-1 torsor equations; torsor construction is separate evidence and not part of this task.

## Files in this folder

- `RESULT.md` — this report.
- `verification.json` — machine-readable: 17 rows (model, rank, S, dims, side, class reps, checks,
  source bundle + source hash), top-level `counts`, `conventions`, `source_files` (37 path/sha256/exists entries), caveats
  and provenance notes.
- `out/unified_table.md` — the table above.
- `direct_selmer/` — recomputed artifacts for the 7 part-2 positives: `results.jsonl`, `sha_side.jsonl`,
  `sha_classes.jsonl` (5 `E'`-side classes), `phi_side_classes.jsonl` (2 `E`-side classes).
- `verify/` — `selmer_classes_verified.jsonl` (5), `phi_side_classes_verified.jsonl` (2),
  `part1_selmer_classes_verified.jsonl` (8), `part1_phi_side_classes_verified.jsonl` (2); all with
  admissibility / image / independence / span booleans.
- `inputs/` — `part2_7.tsv` (sha256 `248bb587...` = part-2 candidates), `part1_10.tsv`
  (sha256 `7ebb2e86...` = part-1 controls).
- `scripts/` — verification copies with only output-path changes from the originals:
  `rank2_sha_side_verify.py`, `extract_rank2_selmer_classes_verify.py`,
  `extract_rank2_phi_classes_verify.py`; plus `verify_selmer_classes.py`, `verify_phi_classes.py`,
  `verify_part1_classes.py`, `build_unified.py`. Diffs and SHA-256 are in
  `out/script_diffs_and_hashes.txt`.
- `logs/` — logs of the recomputations and verification runs.
- `SHA256SUMS` — integrity hashes for the evidence files in this folder (all files except
  `SHA256SUMS` itself and the Python `__pycache__` directory).

## Key artifact hashes

This folder (recomputed; each equal to existing source where noted):

| artifact | SHA-256 |
|---|---|
| `direct_selmer/results.jsonl` (recomputed; differs from existing only in `seconds`) | `8965204f0126ae2e04baf7e23b4eec9bd6f71281247b35c9ce3f3461810115e0` |
| `direct_selmer/sha_side.jsonl` (= existing part-2 file) | `6c3e127aaf5c5505fab8d08433ae17182eff62058db09d2630af33cffa067405` |
| `direct_selmer/sha_classes.jsonl` (= existing part-2 file) | `1aef35e63d148a9aff815e2f7393a4f95aaddc01b50e7c0b3ada4ad7c904b51c` |
| `direct_selmer/phi_side_classes.jsonl` (= existing part-2 file) | `03c3c07cea6479cf98cce76d58db4060d8f628ce63ee14a6c08802326606c965` |
| existing part-2 `results.jsonl` | `f39c37fd9179d0b7d34afe8494526e853ff25dd919ba602356d60e6653a79e63` |
| part-1 `results.jsonl` | `90f3361d2c1debef38ef7184759b302a3209512c54ad6258eb90b5e5921539bb` |
| part-1 `sha_side.jsonl` | `06d7357d722921652398f16c2a0b988abc400700c531c909af9b8d391653af6d` |
| part-1 `sha_classes.jsonl` | `28edf4dfd34c15963b127d7a81ad4be3429f4d7c853531e83f207697e773a8eb` |
| part-1 `phi_side_classes.jsonl` | `f972edf6f38ac49f2e01558f2e834096eaf1ad8332697f1c38d07b8939fcc400` |

BSD remains OPEN. No commit or push was made; no existing evidence was modified.
