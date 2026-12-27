# H1 review 3: captured rgamma reruns, curves 0-3

Reviewer: H1 reviewer (read-only). Date: 2026-12-27. Nothing was rerun, committed, or edited. Scratch work is in the session scratchpad.

## Results per check

**1. Log final line EXIT=0 and log hash.** PASS for all four. Logs end in `EXIT=0`. Hashes match CAPTURE_NOTE for curves 0-2: 5607f811... (c0), 5d49d79a... (c1), 423bbd0d... (c2). Curve 3 has no CAPTURE_NOTE; computed log sha256 = e9b58f77c98505909e1c6765b6e605de435472478ece2f69b8b81ed9126eebac.

**2. Script, params, log hashes.** PASS for curves 0-2; all three match CAPTURE_NOTE and the receipt fields. Curve 3, computed:
- script `h1_rgamma/curve3_N274784/h1_gamma_rigorous.py` = d439029361a36a1ddd5cbb4366aa495156caf351290dab2dd8db84427574d122 (matches receipt `script_sha256`)
- params = f3f57152aded6be7facaedf07ec0e661250729c9de28ef14a55e2784934e2aea (matches receipt `params_file_sha256`)

**3. Only |1/Gamma| bound is the rgamma cover.** PASS for all four. The scripts are identical in structure, with the same line numbers. The only `gamma()` call is `G(z)` at line 294, and `G` is used only at point evaluation (line 355, for the PARI cross-check). The other gamma calls are `gamma_upper` (incomplete gamma) in the tail and M_R terms, and `selftest` lines 86-93. The cover is `acb.rgamma` over 9025 cells (line 120). `m_G = (1/sup|1/Gamma|)·N^0.025·(2π)^-1.95` (lines 300-301) is used in both the tail and M_R.

**4. M recomputed independently** (mpmath, 60 digits, U from the log):

| Curve | N | M (recomputed) | T(M-1)/m_G | T(M)/m_G |
|---|---|---|---|---|
| 0 | 65428 | 7300 | 1.00713680232640812018890299174e-72 | 9.82698927358633522310190770148e-73 |
| 1 | 66848 | 7379 | 1.02311463874310574816034194735e-72 | 9.98550948650480715279475975609e-73 |
| 2 | 88024 | 8481 | 1.00315044131491885201505252264e-72 | 9.82129371334590390586819079564e-73 |
| 3 | 274784 | 15076 | 1.01179478728680985825194300121e-72 | 9.99739532345272576845437376626e-73 |

PASS. Each M is the smallest with T/m_G < 1e-72, and the T(M)/m_G values match the logged tails. The script selects M from the Arb enclosure of the same quantity, and the results agree.

**5. No quartering.** PASS. Log: `quarterings: 0 cells: 9025` for all four. Receipts: `quartering_count = 0`.

**6. Ball.** PASS for all four. PARI `lfun(L,1,3)` was computed with gp 2.19.1 at 100 digits.

| Curve | H1 ball (mid ± rad) | Excludes 0 | Overlaps G4 | PARI \|PARI−mid\| vs rad |
|---|---|---|---|---|
| 0 | 44.17886174258128366… ± 2.48e-73 | yes | yes (same mid, G4 rad 1.91e-73) | 5.2e-74 ≤ 2.48e-73 |
| 1 | 46.59582702503448931… ± 4.07e-73 | yes | yes (G4 rad 3.47e-73) | 2.1e-73 ≤ 4.07e-73 |
| 2 | 45.87613643947683681… ± 3.99e-73 | yes | yes (G4 rad 3.47e-73) | 2.3e-73 ≤ 3.99e-73 |
| 3 | 101.75389103427520006… ± 2.71e-73 | yes | yes (G4 rad 2.38e-73) | 1.6e-73 ≤ 2.71e-73 |

**7. Hygiene.**
- Hand-written: `receipt.json` in the captured folders of curves 0, 1 and 2 (per CAPTURE_NOTE).
- Script-written: `receipt_script_output.json` (c0), `script_receipt.json` (c1), `receipt_script_internal_copy.json` (c2), and `receipt.json` for curve 3 (the script writes it directly).
- The script's `exit_code` is hardcoded to 0 (receipt dict, line 447). The real status is the `EXIT=0` line in the log. Confirmed for all four.

**8. No overwrite of earlier records.** PASS on timestamps. `h1/` receipts were written 02:41-02:58 and `h1_fixedM/` receipts 03:33-03:47, with no later changes. The evidence-root receipts and `summary.md` are untouched. `h1/curve3_N274784/DEVIATION_NOTE.md` (04:18) is a new note, not a receipt; its cited superseded values (M=15467 H1_PASS; M=15106 H1_FAIL) match the receipts. Git does not track these files, so this rests on timestamps only.

## Verdicts

- **Curve 0 (N=65428): ACCEPT WITH CONDITIONS.** Conditions C1, C4.
- **Curve 1 (N=66848): ACCEPT WITH CONDITIONS.** Conditions C1, C4.
- **Curve 2 (N=88024): ACCEPT WITH CONDITIONS.** Conditions C2, C3, C4.
- **Curve 3 (N=274784): ACCEPT WITH CONDITIONS.** Conditions C1 (sidecar missing), C4.
- **Overall: ACCEPT WITH CONDITIONS.**

## H1 status

On this evidence, the H1 numeric criteria pass for all four curves: rgamma-only bound, precommitted M, ball excludes zero, overlap with G4, and PARI containment. H1 can be recorded as complete for curves 0-3, once the conditions below are closed. This does not prove rank 3 and does not prove BSD. Rank 3 still rests on the other certified components, and BSD stays OPEN.

## Remaining conditions

- **C1.** Write a CAPTURE_NOTE for curve 3 with the hashes above, the exact command, and the hand/script status of `receipt.json`. Also update the `DEVIATION_NOTE` status ("pending H1 reviewer") once this review is accepted.
- **C2.** Correct the curve-2 CAPTURE_NOTE: it says `excludes_zero: None`, but the receipt has `ball_excludes_zero = True` and the log says `excludes True`.
- **C3.** Record the provenance of curve 2's `receipt_script_internal_copy.json`. The script writes to `receipt.json` (its path was not renamed), and that file was later replaced by the hand receipt. Who made the copy, and when, is not recorded.
- **C4.** Keep the hardcoded `exit_code` caveat. A new script copy that records the real exit status is needed for future runs; it must not replace these runs.
