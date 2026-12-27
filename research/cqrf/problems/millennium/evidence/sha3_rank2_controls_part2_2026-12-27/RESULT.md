# Rank-2 detection controls, part 2 (queue positions 5,400 to 16,471) and combined result (2026-12-27)

Status: internal, machine-bounded, BSD-conditional oracle. **BSD remains OPEN.** Analytic Sha is the BSD
prediction, not a proof anything about Sha; no claim that Sha is finite. Part 1 files were not changed.
Owner approved widening ("run the rank-2 queue"); the part-1 stopping rule was not applied; every remaining
queue entry was evaluated (`PREREGISTRATION_PART2.md`, sha256 `6e1250c76658bff8404e95fb36305db9a83a42d712a778cb53d61b17e455e7a8`,
written 16:46:22 UTC, before the first oracle batch at 16:46:23). Scoring rules and the PARI positive rule are unchanged from spec section 5; no criterion was adjusted.

## Headline: nothing negative. 0 MISS, 0 false positives, 0 descent errors, 0 timeouts.

## Part 2 (11,072 curves: positions 5,400 to 16,471)
| item | outcome |
|---|---|
| oracle rows | 11,072, all PARI status ok (no timeouts, no errors); 19 batches of 600 on 6 gp workers |
| PARI positives | 7, all unforced (t = -3: r2_52_1980, r2_25_1740, r2_20_910, r2_50_780, r2_24_1365; t = +3: r2_155_1331, r2_174_1009); Sha_an(E)*Sha_an(E') = 9 each |
| Sage/mwrank verification | 7/7 passed all checks; 6/7 full mwrank proof of rank 2 (rank_mwrank 2 on E and E'); 1/7 (r2_155_1331) via PARI-rank fallback, see below |
| oracle classes | 7 `control_unforced`, 11,054 `negative`, 11 `unresolved_nonintegral` |
| blind descent | 11,072 rows, 0 errors, max 7.5 s per curve |
| detection success | 7/7 (excess 2 each, e = s = 2) |
| MISS (oracle-positive, excess 0) | 0 |
| false positives (excess > 0, no 3 in analytic Sha) | 0 |
| true negatives | 11,054 (excess 0) |
| oracle-unresolved (nonintegral Sha_an, excluded from counts) | 11, all excess 0 |
| excess distribution | 0: 11,065; 2: 7 |
| parity, rank-parity, local spans, t = Cassels exponent, conductor | all true on all 11,072 |
| forced curves | 0 in this part (arm T held |t| = 3 only; no |t| >= 5 curve exists in the queue) |

Unresolved (nonintegral, PARI positive rule not met, label `unresolved_nonintegral`, not counted): r2_20_1097, r2_150_31, r2_31_1987,
r2_25_1777, r2_32_1901, r2_34_1987, r2_27_1151, r2_46_907, r2_32_1301, r2_19_1723, r2_25_1609. All have t = +1, Sha_an(E)/Sha_an(E') = 3 exactly in the
displayed digits (e.g. 56.49/18.83), which suggests the computed generators do not give the full Mordell-Weil lattice or the regulator is off by a
square factor (not investigated, outside this task); the descent finds excess 0 on all 11.
These 11 are an unexplained oracle gap, reported here as in part 1 (6 such curves, also excess 0).

### Sage fallback used (labelled)
r2_155_1331 (N = 40,567,318, t = +3): the full `sage_verify.sage` (mwrank rank with proof) produced no output for over 30 min (started 17:06 UTC), and the
`sage_verify_fast.sage` (2-Selmer upper bound) fallback also produced none in about 10 min; both were stopped by me. As in part 1 for r2_124_239, `sage_verify_fast4.sage`
was used: rank 2 from PARI ellrank lower = upper = 2 (Sage `algorithm='pari', proof=True`), `rank_mwrank` null, `rank_mwrank_method` recorded,
all other checks (saturation, regulator vs PARI to 1e-20, L''(1) to 20 digits, modular symbol zero, Sha_an) run and passing
(`work/sage/verify_8.jsonl`; `logs/sage_stall_note.txt`). The other 6 positives used the full original script.
The verify_3 and verify_7 files are empty (stalled runs).

## Combined, part 1 + part 2 = all 16,472 queue entries (`combined_comparison.json`)
| item | part 1 | part 2 | combined |
|---|---|---|---|
| curves | 5,400 | 11,072 | 16,472 |
| PARI/oracle positives (all verified controls) | 10 | 7 | 17 |
| forced controls | 0 | 0 | 0 |
| unforced controls | 10 | 7 | 17 |
| detection success (excess 2, s = 2) | 10 | 7 | 17 |
| MISS | 0 | 0 | 0 |
| false positives | 0 | 0 | 0 |
| true negatives | 5,384 | 11,054 | 16,438 |
| oracle-unresolved (nonintegral) | 6 | 11 | 17 |
| descent errors | 0 | 0 | 0 |
| excess 0 / excess 2 | 5,390 / 10 | 11,065 / 7 | 16,455 / 17 |
| parity, rank-parity, spans, t, conductor all true | yes | yes | yes |

Controls overall: 17 verified controls, all with |t| = 3 (13 at t = -3, 4 at t = +3), all unforced, split (dim Sel^phi, dim Sel^phihat) = (1,4) for t = -3 and (4,1) for t = +3,
all excess 2 = s. Labels unique across the union (16,472). Success criterion (spec section 5: at least 3 unforced controls, 0 failures,
0 unexplained false positives) is met on the full queue: 17 unforced, 0 failures, 0 false positives.

Scope caveats (not adjusted): all controls have t = +/-3, so the test never exercises a forced curve (none in the queue) and only the 3-part of Sha with s = 2 (Sha_an product 9);
the oracle is BSD-conditional; 17 oracle-unresolved curves (nonintegral) are outside the test; excess 0 on a negative is only as informative as the oracle's Sha_an being exactly integral and prime to 3.

## Timing and resources
- Oracle 16:46:23 to 17:05:57 UTC (19.5 min); Sage verification 17:06 to 17:39 (the stalled r2_155_1331 runs dominate); oracle files 17:39:12;
  blind descent 17:40 to 18:01 UTC (21 min, 6 workers, python3.14 without -I, frozen copies sha256 verified equal to 6d8b48e0... and 775ba9ba...). Total about 1 h 16 min wall.
- Disk: outputs 35 MB (637 files); free space during the run 5.6 GiB down to 2.9 GiB (other tools writing); guard of 2 GiB never triggered.

## Hashes
- `oracle.jsonl` `478eba4f29fa25c918f8ee76239be703911bae37dbe0c2b035a6272c9403c005` (ORACLE_SHA256 written 17:39:12 UTC, before the descent).
- `candidates.tsv` `e53da6f056a8c1c050cfad99ac95e106993ccc73ec98d83b0ff609b0f295217a`.
- `results.jsonl` `51797274e492d8fad9e7e42e7ef84150cfb8541e7a6bc642fc49ed1227dc1251`.
- All hashes in `SHA256SUMS`.

## Files
`PREREGISTRATION_PART2.md`, `RESULT.md`, `INDEX.md`, `SHA256SUMS`, `ORACLE_SHA256`, `candidates.tsv`, `oracle.jsonl`, `results.jsonl`, `comparison.json`,
`combined_comparison.json`, `work/` (queue.tsv, oracle raw rows, sage records, tors), `scripts/` (part-1 copies, `run_oracle_part2.py`, `combine_parts.py`), `frozen_code/`, `logs/`.
