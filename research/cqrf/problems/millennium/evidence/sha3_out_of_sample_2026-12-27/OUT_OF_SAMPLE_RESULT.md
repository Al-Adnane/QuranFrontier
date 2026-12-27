# D-T1 out-of-sample calibration, archived rerun (2026-12-27)

Status: machine-bounded, internal. This is a consistency check of the 3-isogeny descent against analytic Sha. It is conditional on BSD for the 3-part and proves nothing about BSD. BSD stays OPEN.

Source of the test: `specs/SHA3_ADVERSARIAL_REVIEW_2026-12-27.md`, section "D-T1. Out-of-sample calibration". The review ran it from scratch files (`runcal.py`, `list.tsv`, `cal_results.jsonl`, `shaep0.gp`, `shaep.gp`) that were never archived. Copies of those files, unmodified, are in `review_scratch_copy/`.

## Counts

| quantity | review | this run |
|---|---|---|
| curves (N <= 2500, rank <= 1, 3 \| #tors) | 995 | 995 (617 rank 0, 378 rank 1) |
| errors | 0 | 0 |
| every local span meets the Schaefer size | yes | 995 / 995 |
| excess 0 | 942 | 942 (564 rank 0, 378 rank 1) |
| excess 2 | 53 | 53 (all rank 0) |
| of which Sha_an(E) = 9, Sha_an(E') = 1 | 3 (1638j3, 1953g3, 2366d1) | 3 (1638j3, 1953g3, 2366d1) |
| of which Sha_an(E) = 1, Sha_an(E') = 9 | 49, split (3, 0) | 49, all with split (dim Sel^phihat, dim Sel^phi) = (3, 0) |
| of which Sha_an(E) = 4, Sha_an(E') = 36 | 1 (2310t4) | 1 (2310t4), split (3, 0) |
| excess > 0 with 3 \| Sha_an(E) Sha_an(E') missing | 0 | 0 |

All counts agree with the review. Curve by curve, the descent output (excess, both Selmer dimensions, Cassels exponent, span flag, E' model) and Sha_an(E) are identical to the review's `cal_results.jsonl` on all 995 labels (`summary.json`, key `review_vs_this_run_differences` is empty). The curve list is the same 995 labels in the same order with the same models and torsion points as the review's `list.tsv`.

Extra detail not in the review: of the 3 Sha(E) = 9 curves, 2 have split (0, 3) and 1 has split (1, 2). On the excess-0 curves, Sha_an(E) and Sha_an(E') are in {1, 4} (932 with 1 and 1, 10 with 4 and 4).

## One point where this run goes further than the review's wording

The review states the output "matched analytic Sha on both E and E' = E/<T> for every curve". Its scratch files computed Sha_an(E') only for the 617 rank-0 curves (`shaep0.gp`: 564 with excess 0; `shaep.gp`: the 53 with excess 2). It did not compute Sha_an(E') for the 378 rank-1 curves. This run computes Sha_an(E') for all 995, including rank 1, with the elldata generator of E'. For all 378 rank-1 curves Sha_an(E) = Sha_an(E') = 1 (the 10 excess-0 curves with Sha_an = 4 are all rank 0). So the review's statement holds for all 995 curves, but the E' part for rank 1 is new here.

## How far the sample is out of sample

- 4 of the 995 labels are already in the descent tool's built-in `CURVES` list: 14a1 (excess-0 control) and 1638j3, 1953g3, 2366d1. Those three are exactly the three Sha(E) = 9 cases in this range. So in the Sha-on-E direction there is no new positive case here.
- The new positive cases are the 49 + 1 where the 3-part sits on E' (Sha(E')[phihat] = (Z/3)^2 from split (3, 0)). None of the 28 rank-1 controls (`sha3_positive_rank_controls_2026-12-27/`) and none of the 3827 rank >= 2 family curves are in this range (rank <= 1, N <= 2500): overlap 0.
- The 942 excess-0 curves are new as negative cases, apart from 14a1.

## What was compared, and how

1. Curve list (`build_list.gp` -> `curves.tsv`). PARI/GP 2.19.1 with elldata 20210301 (`/opt/homebrew/Cellar/pari-elldata/20210301`). `forell` over 11 <= N <= 2500; keep a curve if its number of tabulated generators is <= 1 and 3 divides `elltors` order. T is the first torsion generator of order divisible by 3, times order/3. This is the review's selection rule (`review_scratch_copy/list.gp`). Deterministic: rebuilt twice, same SHA-256.
2. E' = E/<T> by `ellisogeny`, identified in elldata by `ellidentify` (Cremona label, minimal model, generators). Rank of E' from elldata equals rank of E on all 995.
3. Analytic Sha, primary source PARI: rank 0 `lfun(E,1)/ellbsd(E)`; rank 1 `lfun(E,1,1)/(ellbsd(E)*ellheight(E,P))` with the elldata generator P; realprecision 38. Largest distance to the nearest integer over all 1990 values: 7.4e-36.
4. Independent checks of the analytic Sha values:
   - Cremona's table `allbigsha.00000-09999` (ecdata; copied to `allbigsha_input/`, SHA-256 f86b955d..., the same file as in `sha3_family_2026-12-27/allbigsha_SHA256SUMS`). It lists every curve of conductor < 10000 with Sha_an > 1; a label not in it has Sha_an = 1. `allbigsha_crosscheck.py` -> `allbigsha_crosscheck.json`: all 1990 values (Sha_an of E and of E' for 995 curves) agree with PARI, 0 mismatches. The table has 14 entries with N <= 2500, rank <= 1, 3 | #tors; all 14 are in `curves.tsv`, and the only ones with 3 | Sha are 1638j3, 1953g3, 2366d1.
   - Sage: SAGE_PLACEHOLDER
5. Descent (`run_out_of_sample.py`): `run(label, a, T, {"rank", "gens"})` from `sha3_isogeny_descent.py` in family mode, unchanged, the same call as the review's `runcal.py`.
6. Checks per curve, with v = v_3(Sha_an) and excess = dim Sha(E)[phi] + dim Sha(E')[phihat]:
   - C1: excess = 0 exactly when 3 divides neither Sha_an(E) nor Sha_an(E');
   - C2: if v(E), v(E') <= 2, then max(v(E), v(E')) <= excess <= v(E) + v(E') (from 0 -> Sha(E)[phi] -> Sha(E)[3] -> Sha(E')[phihat] and its mirror, assuming Sha_an is the true order, so that 9 means (Z/3)^2);
   - C3: excess even; C4: every local span meets the formula and there was no error.
   All four hold on 995 / 995. C2 applied to every curve (no v above 2 in the range).

## Which descent code was run

Another session was editing `tooling/sha3_isogeny_descent.py` (adding the D-M2/3/5/6 hardening) while this work ran. The first run imported the live file; its SHA-256 was the committed one (6d8b48e0...) at the start and different at the end (`run_log_run1_live_tool.json`). Its results are kept as `results_run1_live_tool.jsonl`.

The run of record therefore used `frozen_tool/sha3_isogeny_descent.py`, a byte-identical copy of the committed file (commit 3d4280cd; also unchanged at HEAD 4ccecc8b; SHA-256 6d8b48e0cc42cf2b979e718b74379c74ec6ac5c179255d86cff0d739a85b43b0), checked at the start and end of the run. Both runs give identical output on all 995 curves (excess, Selmer dimensions, digest). The hardened version now being written was not tested here.

## Software and time

- PARI/GP 2.19.1 (`/opt/homebrew/bin/gp`), elldata 20210301; Python 3.14.8; macOS 26.3.1 arm64, 8 cores; SageMath 10.9 (2026-05-04).
- List build: about 15-19 s wall.
- Descent, run of record: 171.3 s wall with 8 workers (1359.9 s summed over curves), started 2026-12-27T12:04:12Z. The Sage check ran at the same time, so the wall times are inflated. The first run (live tool) took 134.6 s.
- Sage check: SAGE_TIME
- Details: `run_log.txt`, `run_log.json`, `run_log_run1_live_tool.json`.

## What this does not show

- Ranks and generators come from Cremona's tables (elldata). The descent's conclusion that Sha(E)[3] = 0 for excess 0 relies on that rank being correct.
- The comparison is with analytic Sha, that is, with the BSD prediction. Agreement is evidence that the descent is calibrated in both directions (E and E'). It is not a proof of anything about Sha or BSD.

## Files

- `build_list.gp`, `curves.tsv`, `build_list.err` (empty)
- `run_out_of_sample.py`, `frozen_tool/sha3_isogeny_descent.py`, `results.jsonl`, `run_log.json`, `run_stdout.txt`, `run_stderr.txt`
- `results_run1_live_tool.jsonl`, `run_log_run1_live_tool.json`, `run_stdout_run1_live_tool.txt`, `run_stderr_run1_live_tool.txt`
- `sage_crosscheck.sage`, `sage_crosscheck.json`, `sage_crosscheck.err`
- `summarize.py`, `summary.json`
- `review_scratch_copy/` (the review's scratch files, unmodified)
- `run_log.txt`, `SHA256SUMS`

Reproduce: `gp -q -s 1000000000 build_list.gp > curves.tsv`; `python3.14 run_out_of_sample.py --workers 8`; `sage -c "load('sage_crosscheck.sage')" > sage_crosscheck.json`; `python3.14 summarize.py`; `shasum -a 256 -c SHA256SUMS`.
