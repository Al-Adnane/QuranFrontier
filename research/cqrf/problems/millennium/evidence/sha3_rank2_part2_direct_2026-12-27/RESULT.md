# Direct Selmer, Sha side and explicit classes for the 7 part-2 rank-2 controls (2026-12-27)

Status: machine-bounded, internal. BSD remains OPEN. The oracle that selected the curves (analytic Sha) is BSD-conditional. Authority: owner approval in chat ("yes, approve the part-2 spec and run it"); spec `specs/SHA3_RANK2_PART2_DIRECT_SPEC_2026-12-27.md`. Predictions and input hashes were fixed before the run (`PREDICTIONS.json`, `HASHES.txt`, `PREREGISTRATION.md`).

## Result
| criterion | outcome |
|---|---|
| D1 direct record complete, alpha norms are cubes | 7 of 7 |
| D2 direct dimensions equal the predictions and the descent's, excess 2 | 7 of 7: five curves (1, 4), two curves (4, 1) |
| D3 Sha side and point-image dimensions as predicted | 7 of 7 (after the deviation below) |
| D4 explicit nontrivial class not from rational points | 7 of 7: five classes in Q(S,3) (r2_20_910, r2_24_1365, r2_25_1740, r2_50_780, r2_52_1980), two in the minus part of K(S,3) (r2_155_1331, r2_174_1009) |
| D5 originals unchanged | the three originals in `research/ops/` have the same SHA-256 as before (`work/original_hashes.txt`); no part-1 file changed |

Sha sides: r2_20_910, r2_24_1365, r2_25_1740, r2_50_780, r2_52_1980: Sha(E')[phihat] of dimension 2, Sha(E)[phi] = 0 (point images 1 and 2). r2_155_1331 and r2_174_1009: Sha(E)[phi] of dimension 2, Sha(E')[phihat] = 0 (point images 2 and 1). Together with part 1 (10 curves), all 17 rank-2 controls now have a direct Selmer rebuild, a Sha side and explicit classes: 13 on the E' side, 4 on the E side. This matches the oracle's pattern (Sha_an (1, 9) for 13 curves, (9, 1) for 4).

## Deviation from the spec (the first run stopped; reported, not hidden)
The unmodified copy of `rank2_sha_side.py` stopped on r2_155_1331 with its own consistency assertion: the two point images had dimensions 1 and 1, summing to 2 where rank 2 and E(Q)[3] = Z/3 require 3. Investigation (`work/inv155.gp`, `inv155b.gp`, `dbg155.py`): the saturated generators of E and E' are independent (regulators 11.3198...), and E' has a rational 3-torsion point (torsion orders 3 and 3). The script's phi-side image uses only the non-torsion generators of E', so the class of E'(Q)[3] was missing. The copy was patched to include the E'(Q)[3] generator in the phi-side image and to allow three generators in the cube-relation test (`work/diff_rank2_sha_side.txt`, 23 diff lines; the unpatched copy is `work/rank2_sha_side.v1_unpatched.py`). With the patch the two images sum to 3 on all 7 curves. r2_174_1009 has E' torsion trivial and was unaffected. The patch is a change of logic, not only of paths and labels, so the spec's "change only paths and labels" was not met; the original script in `research/ops/` is unchanged. Whether part 1's ten curves were affected is not rechecked here: all ten passed the original assertion, which is the same sum test.

## Limits
- r2_155_1331 has its rank certified only by PARI's matching bounds (mwrank did not finish); its Sha-side result is conditional on rank exactly 2. The two independent generators and the sum of images equal to 3 are consistent with rank 2 but do not prove the upper bound.
- The direct script shares PARI with the descent for number-field arithmetic; it is a second implementation of the Selmer logic, not an independent method.
- D4 classes are the scripts' own outputs (explicit exponent vectors or representatives, each tested against the local conditions inside the script); they were not independently rechecked here.
- No torsors, no Cassels-Tate pairing, nothing about the 3,827-curve family, no BSD claim.

## Files
`PREREGISTRATION.md`, `PREDICTIONS.json`, `HASHES.txt`, `candidates.tsv`, `comparison.json`, `direct_selmer/` (results, sha_side, sha_classes, phi_side_classes), `scripts/` (patched copies), `work/` (diffs, debug, inputs, original hashes), `logs/`, `SHA256SUMS`.
