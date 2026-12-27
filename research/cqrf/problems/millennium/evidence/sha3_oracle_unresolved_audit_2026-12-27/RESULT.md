# Audit of the 17 oracle-unresolved rank-2 rows (2026-12-27)

Status: bounded local diagnosis; PARI/GP 2.19.1 rerun. **BSD remains OPEN.** Analytic Sha is the
BSD-conditional oracle value; nothing here proves Sha is finite or determines its order
unconditionally. No frozen file, comparison.json, oracle.jsonl, RESULT.md or script was edited;
all new output is in this folder.

## Headline

All 17 rows are the **same single-generator / regulator artifact**, not a genuine unresolved
oracle, not a precision/domain error, and not a timeout or error:

- Every one of the 17 has `pari_status = ok` in `oracle.jsonl` and in `work/oracle/raw_*.tsv`;
  0 timeouts, 0 errors (ms range 208–632 ms).
- Every one has `t = 1`, `tors_E = 3`, `tors_E' = 1`, and exactly **one** generator on the input
  `gens` list (raw columns `nG = 1`, `nGp = 1`). In the whole 16,472-row queue these 17 are exactly
  the rows with `len(gens) = 1` (and all are `t = 1`).
- Generation/rank filter recorded `ellrank(E) = [2, 2, s, L]` with `rank_lo = rank_hi = 2` but
  `|L| = 1` for these 17 (e.g. `r2_30_1367`: `[2,2,0,[[12,1]]]`). In `scripts/oracle_worker.gp`,
  `ellsaturation(Em, G, 1000)` cannot add a missing independent generator, and `R = matdet(ellheightmatrix(Em, G))`
  is then the 1x1 determinant `h(P)`, not the 2x2 rank-2 regulator. On `E'` the saturated single
  point is `phi(P)/3` (height `h(P)/3`), so `R_E / R_E' = 3` and `c(E')/c(E) = 9` give
  `Sha_an(E)/Sha_an(E') = 3` exactly — this is the paper's observed exactly-3 ratio, not a Sha fact.
- **Fix:** obtain the missing generator on the 3-isogenous curve `E'` with `ellrank(Ep)` (2 points for
  16/17 at effort 0; `r2_150_31` needs effort 1), saturate at bound 1000 (checked stable at 3 and
  10000), and compute the 2x2 height determinant. For 4 curves (`r2_4_853`, `r2_64_191`, `r2_165_37`,
  `r2_150_31`) `ellrank(E, 1)` also gives 2 points on `E` and the direct E-side regulator/Sha agrees.

## Corrected values

- **15/17:** `Sha_an(E) = Sha_an(E') = 1.0000...` (distance to integer `< 1e-56`).
- **2/17:** `r2_64_191` and `r2_150_31`: `Sha_an(E) = Sha_an(E') = 4.0000...` (distance `< 1e-56`).
  These two are also the only ones with generation `ellrank_s = 2` (PARI's Sha/Tate-Shafarevich
  parameter `r[3]`), and they were the only ones where the raw record's rounded `squares` flag was
  `true` or the value was near a square.
- For all 17, both corrected Sha values are integers, perfect squares, and `3` does **not** divide
  their product (`1` or `16`), so the corrected oracle class is **`negative`**, with `s = 0`.
  The blind descent found `excess = 0`, dims `(dim_sel_phi, dim_sel_phihat) = (2, 1)` on all 17, so
  `excess = 0 = s` matches: all 17 are **`true_negative`**, not oracle-unresolved.
- E-side note: for 4 curves (`r2_4_853`, `r2_64_191`, `r2_165_37`, `r2_150_31`) `Sha_an(E)` was
  computed directly from two points on E (`ellrank(E,1)`), agreeing with the E' value. For the other
  13, direct E-side points were not searched (the second E-generator has large height); the value is
  derived from the direct E' regulator via the isogeny relation `Reg(E)=9*Reg(E')` (with
  `m = [E'(Q):phi E(Q)] = 9` from the recorded descent dims `(2,1)`, excess 0) and `c(E')=9*c(E)`,
  giving `Sha_an(E)=Sha_an(E')`. The same relation was verified numerically on the 4 direct curves.
- Saturation: `r2_19_1723`'s two `ellrank(Ep)` points had regulator `358.418673833897` but
  `ellsaturation(...,1000)` found index 3 (`39.8242970926552`, giving `Sha_an(E')=1`). For all 17,
  saturation at 3 and at 10000 gave the same regulator as bound 1000 after saturation.
- Rank certification: `ellrank(E)` upper bound is 2; two independent points on the isogenous `E'`
  (ellrank, effort 0, or effort 1 for `r2_150_31`) prove `rank(E') >= 2`, hence `rank(E) >= 2` by
  isogeny invariance, so `rank = 2` is certified. (`ellrank(E)`'s one-point output with `r1=2` was
  not relied on for the lower bound.)

## Per-label table

| label | part | N | original Sha_an E / E' (pari) | orig ratio | corrected Sha_an E/E' | E side | corrected class |
|---|---|---|---|---|---|---|---|
| r2_30_1367 | 1 | 13545603 | 52.656153 / 17.552051 | 3 | 1 / 1 | derived | true_negative |
| r2_24_1657 | 1 | 51226155 | 51.150288 / 17.050096 | 3 | 1 / 1 | derived | true_negative |
| r2_4_853 | 1 | 19590851 | 46.504908 / 15.501636 | 3 | 1 / 1 | direct | true_negative |
| r2_64_191 | 1 | 49084517 | 28.034028 / 9.344676 | 3 | 4 / 4 | direct | true_negative |
| r2_23_1931 | 1 | 77182070 | 53.643572 / 17.881191 | 3 | 1 / 1 | derived | true_negative |
| r2_165_37 | 1 | 18463518 | 42.270966 / 14.090322 | 3 | 1 / 1 | direct | true_negative |
| r2_20_1097 | 2 | 23716043 | 56.490199 / 18.830066 | 3 | 1 / 1 | derived | true_negative |
| r2_150_31 | 2 | 34866351 | 22.679872 / 7.559957 | 3 | 4 / 4 | direct | true_negative |
| r2_31_1987 | 2 | 47405846 | 53.824086 / 17.941362 | 3 | 1 / 1 | derived | true_negative |
| r2_25_1777 | 2 | 57493058 | 52.519489 / 17.506496 | 3 | 1 / 1 | derived | true_negative |
| r2_32_1901 | 2 | 35280659 | 57.140878 / 19.046959 | 3 | 1 / 1 | derived | true_negative |
| r2_34_1987 | 2 | 28503515 | 56.478866 / 18.826289 | 3 | 1 / 1 | derived | true_negative |
| r2_27_1151 | 2 | 13114494 | 62.713761 / 20.904587 | 3 | 1 / 1 | derived | true_negative |
| r2_46_907 | 2 | 66072229 | 49.485423 / 16.495141 | 3 | 1 / 1 | derived | true_negative |
| r2_32_1301 | 2 | 3069059 | 47.856246 / 15.952082 | 3 | 1 / 1 | derived | true_negative |
| r2_19_1723 | 2 | 68337626 | 53.794113 / 17.931371 | 3 | 1 / 1 | derived | true_negative |
| r2_25_1609 | 2 | 44759162 | 66.784393 / 22.261464 | 3 | 1 / 1 | derived | true_negative |

Original ratios `Sha_an(E)/Sha_an(E')`, `Reg(E)/Reg(E')` are 3 to ~45 digits and `c(E')/c(E)` is 9
to ~44 digits in every oracle record; see `audit.json` for exact strings.

## Counts (report only; frozen files unchanged)

Original combined `combined_comparison.json`: 16,438 true_negative, 17 detection_success,
17 oracle_unresolved. Reclassifying these 17 as true_negative gives, if combined:
- part 1: 5,390 true_negative + 10 detection_success + 0 unresolved (was 5,384 + 10 + 6);
- part 2: 11,065 true_negative + 7 detection_success + 0 unresolved (was 11,054 + 7 + 11);
- combined: 16,455 true_negative + 17 detection_success + 0 unresolved; excess distribution
  unchanged (0: 16,455; 2: 17); 0 MISS, 0 false positives, 0 descent errors, 0 timeouts.
Frozen `comparison.json` / `oracle.jsonl` / `combined_comparison.json` still carry the original
`oracle_unresolved` labels; edits were not requested and were not made.

## Exact evidence paths

- Part 1: `/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/`
  - `comparison.json`, `oracle.jsonl`, `results.jsonl`, `work/queue.tsv`, `work/gen/out_*.tsv`,
    `work/oracle/raw_*.tsv`, `scripts/oracle_worker.gp`, `logs/oracle.log`
- Part 2: `/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_rank2_controls_part2_2026-12-27/`
  - `comparison.json`, `oracle.jsonl`, `results.jsonl`, `work/queue.tsv`, `work/oracle/raw_*.tsv`,
    `logs/oracle.log`
- This audit: `/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_oracle_unresolved_audit_2026-12-27/`
  - `audit.json` (per-label machine-readable record with source fields, rerun values and corrected
    values), `audit_run.log` (first PARI rerun: E' 2-point regulators, direct E where effort 0),
    `audit_effort.log` (higher-effort rerun, saturation at 3/1000/10000, direct E on 4 labels),
    `resolve_final.log` (40-decimal Sha values), `unresolved_input.gp`, `audit_worker.gp`,
    `audit_effort.gp`, `resolve_final.gp`, `build_audit.py`, `probe_*.gp` (exploratory point/ellrank probes).

## Commands run

```sh
cd /Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_oracle_unresolved_audit_2026-12-27
/opt/homebrew/bin/gp -q -s 512M -D parisizemax=4G audit_worker.gp > audit_run.log 2> audit_run.err
/opt/homebrew/bin/gp -q -s 512M -D parisizemax=4G audit_effort.gp > audit_effort.log 2> audit_effort.err
/opt/homebrew/bin/gp -q -s 512M -D parisizemax=4G resolve_final.gp > resolve_final.log 2> resolve_final.err
python3 build_audit.py
```

## What remains unexplained / caveats

1. Why PARI/GP 2.19.1 `ellrank` returns rank bounds `[2,2]` with only one point in `L` for exactly
   these 17 `t=1`, torsion-3 curves (and one `Ep` at effort 0) was not traced inside PARI; the fix
   does not rely on `r1`, using the upper bound 2 plus two independent points on the isogenous `E'`.
2. Analytic Sha values are BSD-conditional. Corrected classes are oracle-level (`negative` with
   `Sha_an = 1` or `4`) and do not prove finiteness or order of Sha.
3. For 13 of 17, the E-side full regulator was not computed directly from two points on `E`; it is
   derived from the E' regulator and the isogeny relation (`m = 9`, `c(E') = 9c(E)`), and checked
   directly on the 4 curves where `ellrank(E,1)` supplied two points.
4. Saturation was tested at bounds 3, 1000 and 10000; saturation above 10000 was not tested.
