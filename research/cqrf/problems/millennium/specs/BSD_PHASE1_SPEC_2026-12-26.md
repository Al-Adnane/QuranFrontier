# BSD Phase 1 verification specification (Track V): minimality, saturation, external cross-check

Date: 2026-12-26
Status: REVISED DRAFT for owner approval. Track V only. This replaces the earlier draft that
included the occlusion and hearing receipts (now out of scope).
Scope: bounded verification of the computational instrument for elliptic curves over ℚ, plus
one regression receipt. The theory ledger is a separate document: `BSD_PROOF_PROGRAM.md` (Track T).
This file contains no verse/lens framing and no refusal/hearing layer.

## 0. What this does and does not establish

BSD stays `OPEN` (`specs/BSD.md`). Nothing in Phase 1 proves the Birch and Swinnerton-Dyer
conjecture, upgrades its status, or computes Sha for a general curve. A finite box is a finite
box: one twist or rank ≥ 3 curve outside it is untouched. Track V fixes a proven instrument
defect and makes the bounded survey externally checkable. A receipt is an audit artefact,
never a proof.

## 1. Facts on disk (independently verified 2026-12-26)

| # | Fact | Status | Evidence |
|---|---|---|---|
| V1 | 22 tests under `research/cqrf/tests/test_millennium_tooling.py` + `test_millennium_specs.py` | **22 passed in 0.80 s** | `python3.14 -m pytest … -q` |
| V2 | `millennium --check` | `ok: true`, no drift, digest `0e1c5c0f…` | command run |
| V3 | R=10 family: 438 non-singular pairs; R=14: 838; R=20: 1,676 | verified by count | `4a³ + 27b² ≠ 0` |
| V4 | `gp` 2.19.1, `python-flint` 0.9.0, `gmpy2` on python3.14 only | present / absent on bare python3 | `which gp`, imports |
| V5 | `(-11,6)`: N=17, v=[2,−1,1,4] (u=2); `(-16,16)`: N=37, v=[2,0,0,4] (u=2) | verified with `ellglobalred` | gp run |
| V6 | `short_model_is_minimal(-11,6)` and `(-16,16)` return True | **defect confirmed** | scaling-only test: checks `u⁴|a, u⁶|b`; loop condition `u⁴ ≤ max(|a|,1) or u⁶ ≤ max(|b|,1)` never tries u=2 for these pairs; real non-minimality is a general change of variables (translation/param in v) |
| V7 | All 438 R=10 curves have `ellglobalred` u=1 | verified by gp audit (0 non-u=1) | scratch audit |
| V8 | `ellsaturation` available in gp 2.19.1; Cremona `elldata` present (500 files) | present | `/opt/homebrew/share/pari/elldata` |
| V9 | `regulator_diagnosis` uses points from `ellrank`; no `ellsaturation` call | verified by grep | `bsd_leading_coefficient.py` |
| V10 | `ledger_check`, `Q58-03`, `Q18-18`, `Q18-94`, `EPOCH_ANCHOR`, `BARRIER_WALL`, `NOT_INDEPENDENT_ORACLE`; digest `6f15de24` | absent outside old draft | dropped; epoch = `0e1c5c0f…` at commit `bc54697c` |
| V11 | Uncommitted edits to `specs/BSD.md` (+109 lines: survey evidence) and `tooling/registry.py` (+11/−3: PARI scope) | present; reviewed, kept separate | owner decision: keep |

## 2. Milestones (Track V only)

### M0 — Baseline (read-only) — done
- `python3.14 -m pytest research/cqrf/tests/test_millennium_tooling.py research/cqrf/tests/test_millennium_specs.py -q` → 22 passed.
- `python3.14 -m research.cqrf.problems.millennium.millennium --check` → ok, digest `0e1c5c0f…`.
- Record commit (`bc54697c`) and the two digests in the run notes. Nothing written to the repo.

### M1 — Minimality fix (real defect)
- Artifact: `tooling/minimality_audit.py`; output `evidence/bsd_minimality_audit.json`.
- Replace the pure-scaling test with a true minimality check: `ellglobalred(E)[2][1] == 1`
  (or full Tate reduction). Use it in `family()` and the survey.
- Audit on `[-10, 10]` (expect 0 disagreements, since V7 holds) and on the two witnesses
  (both u=2 — the old test must now say non-minimal).
- Pass: disagreement list printed in full; R=10 survey set unchanged (438); tests updated.
- Does not establish: anything about BSD; it fixes a filter.

### M2 — Saturation fix and re-run of the leading-coefficient survey
- Replace the `regulator_diagnosis` ad-hoc integral-point search with `ellsaturation` on the
  `ellrank` points; use the saturated basis for the regulator.
- Re-run `leading_coefficient_survey` on R=10. Expect the 7 quotients `1/9` to become 1;
  report any other change in full (no hand copies).
- Pass: every number comes from the script; deviation and square classification recorded.
- Does not establish: `#Sha` (still `#Sha_pred`, under BSD); no proof of rank ≥ 2 cases.

### M3 — External cross-check against Cremona `elldata`
- Local `elldata` (500 files) is present; check for each box curve with known conductor:
  rank, torsion, Tamagawa product, and (where the table lists it) Sha order; include
  `571b1` (`Sha=4`) and `389a1` (index-3 example) and report matches/mismatches.
- Pass: table and script agree or the mismatch list is printed with the cause.
- Does not establish: BSD; it checks the instrument against a third-party table.

### M4 — One regression receipt for u = 2
- Implement `tooling/receipt_repro.py` (one command) and `evidence/receipt_u2.md` for the
  `(-11,6)` case (and optionally `(-16,16)`), following `BSD_RECEIPT.md`'s numbers, but as a
  regression test of the fixed minimality check, not as a distribution campaign.
- Pass: receipt numbers recomputed by the test; exit non-zero on mismatch; `doesNotEstablish`
  non-empty; `canonical` forbidden phrases absent.
- Does not establish: BSD or any Sha order.

### M5 — Larger box, registry, stop point
- Re-run rank survey and leading-coefficient survey on R=14 (838 pairs) and R=20 (1,676 pairs)
  with the fixed minimality filter and saturation; report new u>1 cases and any non-square.
- Add new tools to `tooling/registry.py` (scope text only; no test assertions on text).
- Run `--check`, the 22-test suite, and the new tests. Do NOT run `millennium --write` until
  the owner approves the diff.
- Pass: `--check` ok; tests pass; diff shown. Phase 1 stops here; Phases 2–4 need a new spec.

## 3. Out of scope (explicit)

- Occlusion receipt (`BSD_OCCLUSION_RECEIPT.md`), hearing note (`BSD_HEARING.md`), and the
  lens/governance layer (`GOVERNANCE.md`) — not part of Track V and not BSD research.
- `ledger_check`, Q-keys, `BARRIER_WALL`, `EPOCH_ANCHOR`, `NOT_INDEPENDENT_ORACLE` (absent on
  disk; not to be invented). Digest `6f15de24` (superseded by `0e1c5c0f…`).
- The Track T proof-program ledger (`BSD_PROOF_PROGRAM.md`) — a document, no code.
- Twin injection, `Sha > 1` study beyond the elldata cross-check, independent L-value
  enclosures, rank ≥ 2 analysis, any statement that BSD is proved or that Sha is computed.

## 4. Decisions recorded

1. Track V only; M1 first; drop M3–M4 of the old draft (occlusion/hearing).
2. Keep the uncommitted edits to `BSD.md` and `registry.py` (reviewed; commit separately).
3. Drop `ledger_check` and the Q-keys; no definition exists in the repo.
4. Frozen epoch: digest `0e1c5c0f…`, commit `bc54697c`; `6f15de24` retired.
5. Gate 2(a) reading confirmed: all 438 R=10 curves are u=1, so excluding u>1 changes nothing
   there; the filter matters for the fixed test and for R=14/R=20.

## 5. Checklist

- [x] M0 baseline recorded (22 passed, `0e1c5c0f…`)
- [ ] M1 minimality audit + fix; disagreement list printed
- [ ] M2 `ellsaturation` + re-run leading-coefficient survey (R=10)
- [ ] M3 elldata cross-check (incl. `571b1`, `389a1`)
- [ ] M4 one regression receipt (`receipt_u2.md`)
- [ ] M5 R=14/R=20 with fixed filter; registry; tests; `--check`; diff shown; no `--write`
- [ ] Track T ledger reviewed (`BSD_PROOF_PROGRAM.md`); BSD remains OPEN
