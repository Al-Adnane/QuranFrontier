# H1 second review: rgamma rerun, curve 3 (y^2 = x^3 + 19x + 16, N = 274784)

Read-only review. No existing file edited, no run repeated, git only queried.

Hashes (sha256):
- rgamma script: d439029361a36a1ddd5cbb4366aa495156caf351290dab2dd8db84427574d122
- rgamma params: f3f57152aded6be7facaedf07ec0e661250729c9de28ef14a55e2784934e2aea
- rgamma log: e9b58f77c98505909e1c6765b6e605de435472478ece2f69b8b81ed9126eebac
- rgamma receipt: c0845ca18df784acb34aae742261e960da6eebc2f35c1ae9c3db7deece97ff93
- curve-0 script: 46b42dfb7edf81aa95204e8ff32f8fe4374de3c9409d7e10c791a8a9595d3380
- superseded curve-3 params: 941145f01190c352bdd2d5080c6006e1b926707ff9c235e24647aab46e3d4918
- superseded curve-3 receipt: f815a287c6c5fdba7ffab1efe9b007ce6187945fe0052def22d7486a66f0d8af

## 1. rgamma is the only bound: PASS (wording caveat)
- U is `acb.rgamma` over 9,025 cells, 0 quarterings (lines 135–152). `m_G = (1/U)·N^0.025·(2π)^-1.95` (lines 300–301). `T_lam`, the M loop and `MR` use this `m_G`.
- `z.gamma()` (line 294) is inside `G(z)`, which feeds `Lval` at circle and PARI points only. Those are Arb point evaluations. They do feed the ball, by design as in G4, so "not the ball" overstates it. The cell bound reaches the ball only through the aliasing term.
- Recomputed m_G matches the receipt. A 121×121 grid gives max |1/Γ| = 1.8234 ≤ U = 2.0678.

## 2. M and tail: PASS
Recomputed at 90 digits, c = 2π/√274784:
- M = 15074: T/m_G = 1.02399540926e-72 (fails)
- M = 15075: T/m_G = 1.01179478729e-72 (fails)
- **M = 15076: T/m_G = 9.99739532345272576845437e-73 < 1e-72.** Strict, smallest M.
- Margin 0.026%. The log stores 88 digits, consistent with the recomputation.

## 3. Ball: PASS
- Midpoint 101.75389103427520006557…, radius 1.10e-73. Excludes zero.
- G4 ball (…578800…, radius 2.38e-73): |Δmid| = 1.60e-73 ≤ 3.48e-73, overlaps.
- PARI lfun(L,1,3) = 101.753891034275200065576…: |PARI − mid| = 3.9e-82, contained.
- Lock: the file has no `selection_locked_before_run` key. It has `no_parameter_change_after_run: true`, a post-run claim inside a pre-run file, so it is not evidence. Pre-run evidence is file times: script and params 03:56, log 04:17, wall 1217.9 s.

## 4. Guard 0 → 3: PASS
`diff` against the curve-0 script shows 8 changed lines, all identity or path: line 12 (usage), 29 (OUT), 44–45 (CURVE dict and G4 path), 443 and 445 (receipt paths), 487 (G4 source), 515 (argv assert "0"→"3"). Numbers are unchanged: r 0.3, R 0.95, N_nodes 260, prec 288, tail 72, cell 0.02, box.

## 5. Log and exit: PASS with defects
- Log `h1_rgamma/curve3_N274784/curve3_rgamma.log` ends `EXIT=0`. The script never prints `EXIT=`, so the line comes from the wrapper.
- `exit_code: 0` is hardcoded at script line 448. Not evidence.
- The receipt has no `outcome` key. It has `h1_outcome: H1_PASS`, which is not empty. The brief's premise does not hold here.
- Sidecar (new file, receipt untouched): log path and hash, EXIT source, outcome from `h1_outcome`, and the hardcoded `exit_code`.

## 6. Superseded record: PARTIAL
- The note's banner says SUPERSEDED. The body still reads as live ("pending H1 reviewer"; "M = 15467 … Passes"). Sidecar should mark the body historical.
- "Original text intact" cannot be verified. The folder is untracked (`git ls-files` = 0), and the note was edited at 04:18, after the 04:17 run. No pre-edit hash.
- Superseded folder h1/curve3_N274784/ keeps its script (02:15), params (02:14) and receipt (02:58). The rgamma run wrote only to h1_rgamma/. The superseded log is absent; the note says it was overwritten, which I cannot verify.

## 7. Batch hygiene (9 runs)
(a) Captured EXIT: only rgamma c3 has `EXIT=0` in its log. fixedM c0, c1, c3 logs have no EXIT line (c1 and c3 receipts record a shell echo). fixedM c2's EXIT was lost. h1 c0–c3 have no logs.
(b) Overlap keys: `overlap_with_g4` (h1 c0, c1; fixedM c0, c1, c3; rgamma), `overlap_with_G4_ball` (h1 c2; fixedM c2), `overlap_with_g4_ball` (h1 c3; fixedM c3). Also `overlap_with_agent1` in several.
(c) Outcome: none empty, but three names: `outcome`, `h1_outcome`, `H1_outcome`. h1 c2 uses `H1_CONFIRMED`, non-standard. fixedM c0 has both `outcome` and `h1_outcome`.
(d) M: no receipt has M top-level. It is under `parameters` in h1 c0 (7300), fixedM c0 (7314), rgamma (15076). h1 c1–c3 have none; fixedM c3's value (15106) is only in its params file.

Classification:
- Missing exit captures (8 runs): blocking for "H1 complete" on curves 0–2, since their h1/ results have no logs. Not blocking for curve 3.
- Outcome and overlap naming, M placement, `H1_CONFIRMED`: resolvable in a sidecar index.

## Verdict
**ACCEPT WITH CONDITIONS** for the rgamma run as curve 3's H1 result (M = 15076, tail 9.9974e-73 < 1e-72, ball excludes zero, overlaps G4, contains PARI).

Conditions: (1) the sidecar states the point-evaluation wording from section 1; (2) it records the log hash, EXIT source, outcome, and the hardcoded `exit_code`; (3) it notes that the lock is by file time and that `no_parameter_change_after_run` is post-run; (4) it marks the DEVIATION_NOTE body historical.

**H1 complete for all four curves: not on present evidence.** Sidecars fix naming and documentation. They cannot supply exit codes for curves 0–2 or the fixed-M runs. Those need a rerun with captured logs, or an explicit owner-accepted caveat "exit not captured."

BSD is not proved by any of this.
