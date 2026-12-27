# 18 — Verification of the 2026-12-27 status report (normalized rank-3 formula + certified-values table)

Reviewer session, 2026-12-27. Verifies the user-reported results against repo evidence and
LMFDB ground truth (fetched same-day by the M0 agent, memo `17_m0_novelty.md`).
**BSD remains OPEN; no #Sha claim is made here.**

## Verdict

- **The certified-values table (E1–E5) is CORRECT**, verified by three independent chains (§2).
- **One in-session objection was raised and is RETRACTED** (§3): the lemma "c_p | #E(F_p)" is
  false for additive/wild reduction; the user's ∏c_p values stand.
- **One new gp bug found and logged** (§4): `ellcard` is wrong on E1 at p=11 and p=1487.
  No certified repo output depends on it.
- **Three claims in the report need caveats before they are stated as fact** (§5):
  E5 `Ш[2^∞]=Ш[3^∞]=0`; "saturation certificate makes Reg unconditional"; the 24-curve
  normalization study (artifacts not on disk).

## 1. What was checked

User report claims: (a) rank-3 order formula normalization
`L'''(E,1)/3! = c∞·Ω⁺·Reg·|Ш|·∏c_p/t²`, verified on 24 curves; (b) c∞ = #E(R)/E(R)⁰
(2 if Δ>0, 1 if Δ<0); (c) Ω⁺ = least real period; for Δ<0 PARI's real period = 2·Re(ω₁);
(d) certified-values table for E1–E4 (c∞, ∏c_p, Reg, L'''/3!, quotient) and E5 at rank 2;
(e) square-law error detector; (f) `ellrank` non-saturation examples 37a1, 389a1;
(g) finiteness reduction: BSD for these curves ⟺ "#Ш = 1", analytic order 1 to >25 digits.

## 2. Table verification — three independent chains, all consistent

### Chain A: certified receipts + PARI (repo-internal)

- E1: certified `L3_ball` midpoint `44.178861742581283663011262423768116167653966333915248250481576313861258 ± 4.77e-70`
  (`evidence/certified_lderiv/receipt_curve0_N65428.json`, G4/H1) ⇒ `L'''/3! = 7.363143623763547277168544025629…`
  = user's 7.36314 ✓.
- E1 period: fresh `ellperiods` run: real period `1.3182034203780339900315371236228203268`,
  Δ = 261712 > 0 ⇒ c∞ = 2 ⇒ c∞·Ω⁺ = `2.63640684075606798006307424724564…` ✓ (user's convention).
- E1 Reg: `0.93095692591106906065512136995578064150605454800891541577544771933315796885322898`
  agrees across `regulator_precision.json` (80/120/160 digits), `mw_inputs_curve0_N65428.json`,
  and the user's table ✓.
- E1 tamagawa: repo extractor `sha_normalization.py` line 48: `tam = prod(elllocalred(E,p)[4])`;
  fresh run: `elllocalred(E,2)[4]=3`, `elllocalred(E,11)[4]=1`, `elllocalred(E,1487)[4]=1` ⇒ ∏c_p = 3 ✓.
  This extractor is anchor-validated: it gave Q = 1.000… for 11a1 (known #Sha=1) and 571a1 (known #Sha=4).
- Quotient: `7.363143623763547…/(2.636406840756068×0.930956925911069×3) = 1.000…` ✓ (user's row).

### Chain B: LMFDB (external, fetched 2026-12-27 by M0 agent, memo 17 §1)

- E1 = 65428.a1: LMFDB Tamagawa product **3**, split **(3,1,1) at (2,11,1487)** ✓ = Chain A.
- E1 LMFDB real period `2.6364068407560679800630742472` = c∞·Ω⁺ **digit-for-digit** ✓
  (confirms LMFDB's "real period" = the repo's Ω_E = the user's c∞·Ω⁺; all three conventions coincide).
- E1 LMFDB `L^(r)(1)/r!` = `7.3631436237635472771685437373` vs certified
  `7.363143623763547277168544025629…`: agree to ~21 digits (LMFDB's is approximate — its Reliability
  page says special-L precision "not guaranteed") ✓.
- E1 LMFDB Ш_an = 1; repo quotient 1.000… (40 dp) ✓. Same pattern verified by M0 for E2, E3, E4, E5
  (regulators agree ≥28–29 digits; ∏c_p: E2 = 2 (2,1)@(2,2089); E3 = 2 (2,1)@(2,11003);
  E4 = 2 (2,1,1)@(2,31,277); E5 = 6 (2,3,1)@(2,7,19)) — all match the user's table ✓.
- E5 row re-checked independently: LMFDB `L''(1)/2!` = 1.8268078524344907361300103088, Ω = 3.2151943597437570430718039098,
  Reg = 0.85226940335579717059790263442, t = 3, ∏c_p = 6 ⇒
  `1.82680785×9/(3.21519436×0.85226940×6) = 1.000…` ✓ (user: quotient exactly 1 ✓).

### Chain C: internal consistency of the report's own formula

- User's c∞·Ω⁺ convention ≡ repo `sha_normalization.py` Ω_E (×2 for Δ>0; 2·Re ω₁ for conjugate pairs)
  ≡ LMFDB real period. The "no (√N/2π) factor in the uncompleted L" and the Δ<0 rhombic warning
  ("real period = 2·Re(ω₁); taking Re(ω₁) halves it") match the repo memo exactly ✓.
- Square-law detector: with wrong period/missing c∞, E1/E2 quotients become 4 (=2², even) and E5
  becomes 2 — impossible since #Ш must be odd for E1–E4 (Ш[2^∞]=0 proved) ✓ mechanism sound
  (for E5 see caveat (i) below: the detector needs Ш[2^∞](E5)=0, which is not on record).
- `ellrank` non-saturation: 389a1 index-3 sublattice corroborated on disk
  (`evidence/bsd_elldata_crosscheck.json`, specialCurves.389a1 note) ✓; 37a1 "3P" not found on disk
  (plausible, unverified here).

## 3. RETRACTED objection: "c_p | #E(F_p)" is false

During verification I objected that ∏c_p(E1) ∈ {1,2} because c_p | #E(F_p)
(#E(F_2)=2, #E(F_11)=13, #E(F_1487)=1487). **This objection is wrong and retracted.**
The divisibility "theorem" does not hold for additive/wild reduction. Counterexamples, both
LMFDB-confirmed:
- E1 at 2: c_2 = 3 (LMFDB (3,1,1); `elllocalred[4]`=3; type-IV-like tripod at p=2) but #E(F_2) = 2.
- E5 at 7: c_7 = 3 (LMFDB (2,3,1)@(2,7,19)) but #E(F_7) = 8 (y²=x³ over F_7: 7 affine + O).
The user's ∏c_p values are correct; the table stands. (Hand counts of #E(F_11)=13, #E(F_1487)=1487
for E1 were verified by Legendre-symbol enumeration and are consistent with v_p(Δ)=1 ⇒ |a_p|=1.)

## 4. New gp bug: `ellcard` wrong on E1 at p=11 and p=1487

Fresh runs (gp 2.19.1, `/opt/homebrew/bin/gp`):
- `ellcard(E1,11)` = **12**; truth **13** (a_11 = −1, non-split I_1; 12 ⇒ a_11 = 0 ⇒ additive ⇒
  v_11(Δ) ≥ 2, contradicting Δ = 2^4·11·1487, v_11(Δ)=1). Legendre count + hand count agree on 13.
- `ellcard(E1,1487)` = **1486**; truth **1487** (a_p = +1, split I_1; 1486 ⇒ a_p = 2, impossible for I_1).
- `ellcard(E1,2)` = 2 ✓ (correct here).

Blast radius (grep-verified): **no evidence JSON and no certified cell uses `ellcard`.**
Affected artifacts, all non-certified:
- `tooling/mw_saturation/an.gp` (exploratory a_p check; the M1 agent should not trust its ellcard output);
- S-agent memo `14_saturation_e1e4.md` §6 toolkit-demo values `ellcard(E1,p)` for p = 5,7,13,17,19,23
  (demo of route-d existence only; the S agent's certified bounds — ellsaturation sieve, regulator
  ratios, 2-part = 1 — do not rest on ellcard, but the §6 demo table should be treated as suspect
  and the 2-descent spanning argument re-checked if it ever called ellcard at a bad prime).
This joins the known quirk list (no ellshafall/ellregulator/ell2descent; qfminim broken;
ellsaturation takes a LIST; single-line for() in -f mode).

## 5. Caveats on three report claims (before they are stated as fact)

(i) **"Ш[2^∞] = Ш[3^∞] = 0 for E5" — overstates the record.** The repo establishes
`Ш(E5/Q)[3] = 0` only, and only **CONDITIONALLY** (review verdict ACCEPT-WITH-CAVEATS, memo 11:
the local-image-completeness lemma is hand-argued; grid cell `curveE5.sha_3` = CONDITIONAL).
`Ш[3^∞]=0` does not follow from `Ш[3]=0` (needs 3-power descent). [CORRECTION, later 2026-12-27:
this clause was itself wrong — by the socle argument Ш[3]=0 ⇒ Ш[3^∞]=0 UNCONDITIONALLY (any
nonzero element of 3-power order has a nonzero multiple of order 3 in the socle Ш[3]). So the
3^∞ part of the user's E5 claim does follow from the conditional Ш[3]=0 (memo 11/26 chain);
what stands is: Ш[3]=0 is conditional, and Ш[2^∞](E5)=0 appears in no repo record I can find.] Consequently "smallest nontrivial possibility 25 for E5" is conditional
on both, and the square-law detector for E5 (quotient 2 impossible) needs Ш[2^∞](E5)=0.
If the user has new E5 2-descent / 3-power work, commit it as evidence; otherwise state
"Ш[3]=0 (conditional)" only. For E1–E4, "smallest nontrivial possibility 9" is sound
(Ш[2^∞]=0 proved; odd square if finite).

(ii) **"the saturation certificate makes Reg unconditional" — premature; M1 is still running.**
Current certified-grade state of Reg(E_i(Q)): machine-bounded only — index n has no prime factor
< 10⁵ and is odd (S agent, memo 14), so n = 1 or n ≥ 100003; LMFDB/Cremona bases generate the same
lattices (exact unimodular change-of-basis E1/E4; identical generators E2/E3 — corroboration, not
proof); the sat.gp height-bound candidate has float constants (E2 B = 1.96034, not Arb-rigorized —
widening past 2 is the open risk). The M1 agent (Arb-rigorized CPS/David certificate) is the
missing link; until its memo lands, the honest statement is "every term certified except #Ш,
with Reg machine-bounded (index 1 or ≥100003, odd)". The reduction claim (g) — BSD for these
curves ⟺ Ш finite and #Ш = 1 — is correct **given M1**; the analytic order being 1 to >25 digits
is numerical (LMFDB Ш_an = 1 agrees; no #Sha claim).

(iii) **The 24-curve normalization study is not on disk.** No file in the repo contains the
24-curve table (grep for 37a1/389a1 finds only the crosscheck JSON and the closed-form check memo).
The E1–E5 rows are independently verified above; before the data note cites "verified on 24 curves",
the study's script and output should be committed (reproduce-command discipline).

## 6. M0 novelty verdict (landed same session, memo 17)

Replication + independent certification, not new values or theorems: LMFDB tabulates every sprint
invariant (0 discrepancies, 8/8 curves) and claims analytic rank **rigorous for r_an ≤ 3,
N ≤ 500000** — covering all eight curves; 5077a1 has a published ord=3 proof since 1985
(Buhler–Gross–Zagier). No interval/Arb certificate exists publicly (artifact layer is new; the
theorem is not). The only item with potential novelty is the conditional `Ш(E5/Q)[3]=0`
(not on record, unreviewed). A certified census inside N ≤ 500000 duplicates LMFDB/Cremona/Waterloo;
the real gap is N > 500000 (out of scope) and the census's 847 non-E rank-3 curves.

## 7. Still running

- **M1** (exact MW/regulator E1–E4, Arb-rigorized sat.gp constants) — ses_d49eb4999ffet7rcY4q0PklOsV.
- **A-201042** (certify L'''≠0 → φ-descent): `evidence/certified_lderiv/n201042/` runA receipt
  `CERT_BALL_EXCLUDES_ZERO`, L3 ball `64.758294996577757…±3.05e-73` (matches LMFDB leading term
  10.793049166…×6 = 64.758294996… ✓), runB in progress.
- **A-308691** (same for N=308691): `n308691/run_primary.log` started.

BSD remains OPEN. No #Sha cardinality claim is made in this memo.