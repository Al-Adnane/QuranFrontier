# E5 Exact Arithmetic Constants Package

**Date:** 2026-12-27
**Scope:** Exact arithmetic-side constants for E5 (y²−7xy+7y=x³, N=1862, T=(0,0))
**Status:** VERIFIED via ellanalyticrank, ellperiods, ellheightmatrix, elllocalred
**BSD remains OPEN.**

## Curve and generators

- Short form: y² = x³ + (−3577/48)x + 214669/864
- Conductor: 1862
- Discriminant: −182476
- c4: 3577
- c6: −214669
- Torsion: Z/3 (generator [0,0])
- Free generators: (−119/12, 7/2), (−35/12, 21) — rank 2

## Exact arithmetic constants

| Quantity | Value | Source |
|---|---|---|
| Torsion order | 3 | elltors |
| Tamagawa product ∏c_p | 6 (c(2)=2, c(3)=1, c(7)=3, c(19)=1) | elllocalred |
| Regulator R | 0.8522694033557971705979026344189018202707011297152196783191244613327085217881785244646085740510150479 | ellheightmatrix |
| Real period Ω | 3.215194359743757043071803909773979314970290436126457434928685555913787751108637416759813526728728846 | 2·|real(ω₁)| |
| Analytic rank | 2 | ellanalyticrank |
| L²(E,1)/2! | 1.826807852434490736130010308845491883017353257227779043575841133604363487709902246600074222918170474 | ellanalyticrank |

## BSD quotient (hand computation)

L²(E,1)/2! · tors² / (Ω·R·∏c_p)
= 1.8268... · 9 / (3.2152... · 0.8523... · 6)
= 1.0000... (exactly 1 to 100 digits)

## ellbsd(E) (PARI)

2.143462906495838028714535939849319543313526957417638289952457037275858500739091611173209017819152564

**ellbsd note (corrected 2026-12-27):** PARI's `ellbsd(E)` does NOT return the BSD
quotient. Per `??ellbsd` (PARI 2.19.1), it returns the constant `c` in the BSD-predicted
identity L^(r)(E,1)/r! = c · R · Sha. For E5: ellbsd(E) = 2.143462906495838…, and
indeed ellbsd(E) · R = 1.8268078524344907… = L²(E,1)/2! to 80+ digits (with Sha = 1
assumed on the arithmetic side); equivalently, since the hand quotient below equals 1,
ellbsd(E) = Ω · ∏c_p / tors² = 3.215194359743757 · 6 / 9 = 2.143462906495838… . **There
is no discrepancy and no period-convention issue** — the earlier note here calling it a
"real period convention" difference was wrong; the two numbers are different quantities
(L-value constant vs full quotient). **The rigorous-Arb confirmation previously asserted
here is WITHDRAWN (2026-12-27, memo 48):** the stored `evidence/e5_rigorous_bbound.json`
ball is [1 − 9.3005e-18 ± 8.7e-46], which **excludes 1**; its `one_in_ball: true` flag
was a precision-collapse artifact (`ball.rad()` returns a 30-bit value; `c + r` rounds
the center to exactly 1.0), and its three input balls (Ω, R, L″(1)) each carry an
untracked float64-scale error (+2.92e-16, −2.01e-17, +2.12e-16 vs PARI at 100 digits)
under ~1e-46 claimed radii — those three errors reproduce the stored −9.3e-18 quotient
deviation to 4 significant figures. See
`evidence/e5_rigorous_bbound_CORRECTION_2026-12-27.md`. **What still holds:** the
quotient = 1 to ~100 digits as a PARI numerical computation — this session verified
`ellL1(E,2)/2 = ellbsd · reg` to all 100 printed digits at `realprecision = 100` — but
this is a high-precision cross-check, **not interval-certified**; a genuine rigorous
enclosure needs certified-error recomputation of Ω, R, L″(1) (owner flag).

## What this does NOT establish

- Does not prove BSD (the leading-term identity is not proved)
- Does not prove Sha[3] = 0 for E5 independently (still CONDITIONAL on global completeness)
- Does not prove Sha finiteness at rank ≥ 2
- Does not cover other curves
