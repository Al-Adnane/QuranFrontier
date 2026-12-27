# Sha[3] descent code hardening (review items D-M2, D-M3, D-M5, D-M6), 2026-12-27

Scope: `tooling/sha3_isogeny_descent.py` (target) and `tooling/sha3_family_run.py` (the family-mode runner, which is where the D-M6 wording and the per-curve D-M5 record live). Review: `specs/SHA3_ADVERSARIAL_REVIEW_2026-12-27.md`. BSD stays OPEN. This hardening proves nothing new about Sha. It adds runtime checks and corrects descriptions.

## Result

- Not one curve fired a new assertion. That covers the 9 named curves and controls, the 28 rank-1 controls, a 228-curve sample (200 family + 28 controls) and the full family of 3,827 curves.
- Every pre-existing output field is identical to the stored results, digest included, on every curve rerun. The full family gives 3,827/3,827 records and 80,367 field comparisons, 0 mismatches and 0 errors.
- `reproduce_sha3_note.sh`, unmodified, PASSes: 9/9, 28/28, 50/50.
- `sha3_probe.py --check` and `sha3_e5_selmer.py --check` print "check OK" and exit 0.
- Tests: 16 new and 6 existing, 22 passed.

## Diff summary (full unified diff: `hardening.diff`)

`tooling/sha3_isogeny_descent.py`: sha256 6d8b48e0... before, 5b2814fb... after. 126 lines changed, almost all additions.

- **D-M3 (precision)**
  - `sample_local` now prints a 4th column for each sampled y: the relative precision `padicprec(y,p) - valuation(y,p)`.
  - `run()` calls `check_relprec` on every sample. That raises `PrecisionError` (an explicit raise, not an `assert`) unless the relative precision is at least 2 at p = 3 or at least 1 at every other prime.
  - No sample is filtered or dropped. An unparsable sample line also raises.
- **D-M5 (independence)**
  - New `mw_independence(a0, gens, rank)`. It requires that every generator is on E0, that #gens equals the rank used, that each canonical height is > 1e-20, and that the normalised height-matrix determinant det(H)/prod(H_ii) is > 1e-20 (PARI `ellheightmatrix` at `\p 60`).
  - It raises `IndependenceError` otherwise, and also if the GP output is incomplete.
  - It runs in both modes: family mode uses the Cremona generators, single-curve mode the `ellrank` points.
  - It is a NUMERICAL check, not an exact one. For scale, a dependent pair [P, 2P] on 8255g1 gives about 1.6e-76.
  - `height_matrix_det` uses PARI's height normalisation, which may differ from Cremona's regulator convention by a power of 2. Only nonvanishing is used.
- **D-M2 (relabelled)**
  - The comment that called `ratio_from_local_dims` a "duality cross-check" now says it is a consistency identity. For each p, dim_phi_side - 1 = v3(c_p(E')/c_p(E)), plus v3(u_E') - v3(u_E) at p = 3. That is the same data as `cassels_ratio_exp`, so the comparison in `conclusion` cannot fail.
  - The JSON key and the `conclusion` strings are unchanged, because they are inside the digest.
  - The status is stated in `res["hardening"]["ratio_from_local_dims_status"]`, in the module docstring and in the CLI output.
- **New data is stored after the digest.** `res["hardening"]` (min relative precision per prime, the independence record, the D-M2 status) is attached after the digest is computed. The digest and all earlier fields are byte-identical to the pre-hardening code.

`tooling/sha3_family_run.py`: sha256 775ba9ba... before, b645e218... after. 32 lines changed.

- **D-M6 (wording)**
  - The docstring no longer calls the root-number test "a test of every local factor computed".
  - It now says that `parity_ok` tests only the parity of the product of the local factors (the sum of their v3 exponents mod 2), not their direction. Inverting a Tamagawa ratio or the u ratio leaves it unchanged. The direction is fixed by review finding 2 and by D-T1.
  - An inline comment says the same. The key `parity_ok` is kept, because `sha3_family_summary.py` and `n2_audit.py` read it and stored records carry it.
- **D-M5 per-curve record**
  - The hardening data goes to a sidecar `OUT.hardening.jsonl`, one line per curve with label, hardening and error.
  - The main `OUT.jsonl` keeps exactly the pre-hardening field set, so the existing comparators (`reproduce_sha3_note.sh`, `compare_task1.py`) stay unmodified and still test full identity.
- **Loud failure.** Errored curves are listed at the end and the runner exits 1. Before, it exited 0 even when some records carried "error".

Other code checked for "parity check" wording:
- `sha3_family_summary.py` and `n2_audit.py` only use the key name. They were left unchanged.
- `ext_sha_bench.py:1159` "parity check" is a different test: root number against analytic rank. Left unchanged.

New file `tests_sha3/test_sha3_hardening.py` has 16 tests:
- precision thresholds: pass at the threshold, raise below it at p = 3 and at other primes;
- an end-to-end `PADIC_DIGITS = 1` run that trips `PrecisionError` (at `PADIC_DIGITS = 2` the p = 3 samples have relative precision exactly 2 and pass);
- the independence check: real 8255g1 generators pass and rank 0 with no generators passes, while [P,P], [P,2P], the torsion point T, wrong counts (1 generator for rank 2, 2 for rank 3) and a point off the curve all raise; a family `run()` with dependent generators aborts;
- the 8255g1 digest equals the stored digest;
- the ratio identity.

No `--check` flag exists in `sha3_isogeny_descent.py`, and none was added. The reproduction script and the reruns below play that role.

Files not touched: bsd_evidence.json, registry.py, specs/BSD.md, BSD_CYCLE1_*, BSD_PHASE1_*, bsd_leading_coefficient.py, proof_ledger.py, research/cqrf/tests/test_millennium_tooling.py, `task1_code_copy/`, paper/. `millennium --write` was not run. Nothing was committed.

## Commands run and outputs (python3.14 without -I, PARI/GP 2.19.1)

| # | Command | Code sha256 (descent / runner) | Result | Wall time |
|---|---|---|---|---|
| 0 | `bash tooling/reproduce_sha3_note.sh` (baseline, before edits) | 6d8b48e0 / 775ba9ba | PASS 9/9, 28/28, 50/50 | 39.4 s |
| 1 | `bash tooling/reproduce_sha3_note.sh` | 5b2814fb / b645e218 | PASS 9/9, 28/28, 50/50, exit 0 (`reproduce_after_hardening.log`) | 17.4 s |
| 2 | `python3.14 tooling/sha3_family_run.py evidence/sha3_repro_2026-12-27/task1_input.tsv rerun228_results.jsonl --workers 5` | same | FINISHED, exit 0, 0 errors (`rerun228_run.log`) | 41.7 s |
| 3 | `python3.14 evidence/sha3_repro_2026-12-27/compare_task1.py rerun228_results.jsonl <family results.jsonl> <controls results.jsonl>` | – | family 200/200, controls 28/28, 4,788 field comparisons, 0 mismatches, 0 errors (`rerun228_comparison.json`) | <1 s |
| 4 | `python3.14 tooling/sha3_family_run.py evidence/sha3_family_2026-12-27/family_list.tsv full_family_results.jsonl --workers 6` | same | FINISHED, exit 0, 0 errors (`full_family_run.log`) | 23 min 41 s |
| 5 | `compare_task1.py` on step 4 output | – | family 3,827/3,827, 80,367 field comparisons, 0 mismatches, 0 errors (`full_family_comparison.json`) | <1 s |
| 6 | `python3.14 tooling/sha3_probe.py --check` | same | `sha3_probe check OK: schema=SHA3-PROBE-1.0, E5 quotient=[-7, 0, 7, 245, 2058], dim_sel3_lower_bound=3`, exit 0 | 2.4 s |
| 7 | `python3.14 tooling/sha3_e5_selmer.py --check` | same | `sha3_e5_selmer check OK: schema=E5-SELMER-1.0, dim_sel_phihat=1, dim_sel_phi=2, sha3_zero=True`, exit 0 | 2.4 s |
| 8 | `python3.14 -m pytest -q research/cqrf/tests/test_sha3_isogeny_descent.py research/cqrf/problems/millennium/tests_sha3/test_sha3_hardening.py` | same | 22 passed (`pytest.log`) | 6.7 s |

Block A extra check: the 9 fresh certificates from run 1 (`blockA_certs_after_hardening.json`) were compared with the 9 fresh certificates from baseline run 0, both from the reproduction work directories. Every field is identical, digest included, once the new `hardening` key is excluded. The reproduction script itself does not compare block A digests, because the stored certificates predate `local_cassels_exp`.

## Observed margins of the new checks

| Set | Curves | min relprec, p = 3 (need 2) | min relprec, p = 2 (need 1) | min relprec, other p (need 1) | independence passed | smallest det(H)/prod(H_ii) |
|---|---|---|---|---|---|---|
| Block A (named + rank-0 controls) | 9 | 6 | 1 | 9 | 9/9 (6 have rank 0) | 0.653 (201042o1) |
| 200 family + 28 controls | 228 | 6 | 1 | 9 | 228/228 | 0.710 (201042o1) |
| Full family | 3,827 | 6 | 1 | 9 | 3,827/3,827 (3,811 with 2 generators, 16 with 3) | 0.688 (490945j1) |

At p = 2 the minimum is exactly the threshold 1. This is consistent with the review's measurement. At p = 2 only the valuation is used (h = 1), so one digit is enough. At p = 3 the margin is 6 against the required 2.

## Provenance notes (honest)

- An earlier hardened version (sha256 30bb5cef...) lacked the zero-diagonal guard and the missing-key check in `mw_independence`. A torsion-point test exposed the gap, as a KeyError rather than IndependenceError. Partial outputs from that version are in `superseded_prefinal_hash_30bb5cef/`: a reproduce PASS, 228/228 identical, and 1,126 family curves before the run was stopped. Every result above uses the final hash 5b2814fb.
- The stored family results (`evidence/sha3_family_2026-12-27/results.jsonl`) and the code hashes pinned in `INPUT_SHA256SUMS`, `SHA3_NOTE_MANIFEST.json`, `REPRO_RESULT.md`, `CONTROLS_RESULT.md`, the out-of-sample run files, `paper/NUMBERS.md`, `paper/audit/audit_family.out` and `paper/sha3_family_note.tex` refer to the pre-hardening code (6d8b48e0 / 775ba9ba). None of them was edited. The hardened code reproduces those stored outputs exactly (step 5). The pins should be updated by whoever owns the manifest and the paper, if the note is to cite the hardened code.
- The independence check is numerical (floating-point height matrix), not an exact proof of independence.

## Files in this directory

`PRE_HARDENING_SHA256.txt`, `final_code_hash_at_run.txt`, `hardening.diff`, `reproduce_after_hardening.log`, `blockA_certs_after_hardening.json`, `rerun228_results.jsonl`, `rerun228_results.hardening.jsonl`, `rerun228_run.log`, `rerun228_comparison.json`, `full_family_results.jsonl`, `full_family_results.hardening.jsonl`, `full_family_run.log`, `full_family_comparison.json`, `check_sha3_probe.log`, `check_sha3_e5_selmer.log`, `pytest.log`, `superseded_prefinal_hash_30bb5cef/`, `HARDENING_RESULT.md`, `SHA256SUMS` (written last; covers the two changed tooling files, the new test file and every output here).
