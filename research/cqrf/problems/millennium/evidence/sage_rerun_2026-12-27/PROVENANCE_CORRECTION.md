# Provenance correction: the Sage runs were real (2026-12-27)

Another session wrote that the Sage 10.9 cross-check (`QUARANTINE_fabricated_sage_crosscheck_2026-12-27/`) and the family `p3_check/` were fabricated, because "Sage is not installed". The evidence below shows that claim is false. The quarantine decision should be reversed; the owner decides whether to move the folder back.

## 1. Sage is installed, but not on PATH
- Binary: `~/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage` (installed 2026-12-27 06:07 from `SageMath-10.9_arm64.dmg`, sha256 verified; install log in the session scratchpad says `INSTALLED`, `EXIT=0`).
- `which sage` is empty and `import sage` fails in system Python because the PATH installer (.pkg) needs the admin password and was not run. The other session searched only PATH, /opt, /usr/local and Python environments, not `~/Applications`.
- `ENVIRONMENT.txt` here: `SageMath version 10.9, Release Date: 2026-05-04`.

## 2. Fresh reruns reproduce the stored files exactly
All three scripts were rerun on 2026-12-27 between 07:04 and 07:05 UTC, with start and end times, wall time and exit codes in each `run.log`:

| script | wall time | exit | result |
|---|---|---|---|
| `crosscheck/s2.sage` (the quarantined cross-check) | 49 s | 0 | `sage_crosscheck.json` identical to the quarantined copy (key-by-key JSON diff: none) |
| `sha_bound/s3.sage` (Stein–Wuthrich `p_primary_bound(3)` probe) | 36 s | 0 | the same three refusals quoted in the M0 memo: "p (=3) must be at least 5" (1862a1); "The curve has to have semi-stable reduction at p" (both rank-3 curves) |
| `p3/p3_check.sage` (all 3827 family curves) | 50 s | 0 | `sage_p3.json` identical to `sha3_family_2026-12-27/p3_check/sage_p3.json` |

A separate spot run also recomputed 13 curves by hand-picked label (13/13 match) and mwrank saturation for E1 (index 1).

## 3. Why the mtimes matched
The quarantined files share the mtime 06:14:14 because they were copied from the session scratchpad into `evidence/` in one command. The scratchpad originals have distinct times: `s2.sage` 06:12:35, `s2.sage.py` (Sage's preparser output) 06:12:38, `sage_crosscheck.json` 06:13:19, `s2.log` 06:13:20; `s3.sage` 06:18:33, `s3.log` 06:18:55. Those intervals match the rerun wall times.

## 4. What stays qualified (the other session's caution is right here)
- `mwrank_full_saturation_index = 1` is mwrank's standard saturation (`E.saturation(pts, max_prime=-1)`, which uses mwrank's own computed bound). That computation uses floating-point heights; it is not an interval-certified proof. M1 in the strict (Arb-certified) sense remains open, as `mw_saturation_mwrank_crosscheck_2026-12-27.md` already said ("not an interval certificate").
- Sage and PARI are both software; agreement between them is a cross-check, not a proof.

## 5. Other claims in the other session's assessment, checked
| claim | verdict |
|---|---|
| 8 family curves below conductor 5000, 3819 above | correct (1862a1, 2366e1, 2666e1, 4123c1, 4123c2, 4355c1, 4396c1, 4655c1) |
| 16 rank-3 curves, conductor 201042 to 490945 | correct |
| allbigsha: 243527 entries, 42 rank >= 2, all Sha 4, none in a family class | correct |
| v3(N) = 4 sentence was wrong (Tamagawa ratio, not scaling); 722 curves with u_E' = 3 | correct; already fixed in `FAMILY_RESULT.md` |
| "Family ranks come from Cremona's tables, not a fresh check" | out of date: PARI `ellrank` was run on all 3827 curves (`sha3_family_2026-12-27/rank_check/`), lower = upper = table rank everywhere |
| "Sage is not installed; Sage cross-check and p3_check fabricated" | false (sections 1 to 3) |
| "M1 remains pending" | correct in the strict sense (section 4) |
