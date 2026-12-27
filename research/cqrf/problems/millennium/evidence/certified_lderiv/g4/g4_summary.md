# Certified L'''(E,1): G4 independent reproduction

Date: 2026-12-27. Reviewer: G4 agent (agent 2). Convention: raw L'''(E,1), not divided by 3!.
Script: research/cqrf/problems/millennium/tooling/certified_lderiv_g4.py (independent implementation; the G1-G3 builder was not imported).
Parameters were fixed in the script's PARAMS before the first run: r = 0.3, R = 0.95, N_nodes = 260, precision 288 bits, tail target 10^-72. The receipts record them.

## Results

| Curve | N | G4 outcome | G4 ball for L'''(1) (real part) | Agent-1 ball | Overlap | Excludes zero (G4 / agent 1) |
|---|---|---|---|---|---|---|
| y^2 = x^3 - 16x + 1 | 65428 | G4_CONFIRMED | 44.178861742581283663011262423768116... +/- 1.4e-73 | 44.178861742581283663011262423768116... +/- 3.7e-64 | yes | yes / yes |
| y^2 = x^3 - 13x + 4 | 66848 | G4_CONFIRMED | 46.595827025034489317849361218013423... +/- 1.4e-73 | 46.595827025034489317849361218013423... +/- 4.2e-64 | yes | yes / yes |
| y^2 = x^3 + 14x + 1 | 88024 | G4_CONFIRMED | 45.876136439476836810212156614894550... +/- 1.2e-73 | 45.876136439476836810212156614894550... +/- 4.3e-64 | yes | yes / yes |
| y^2 = x^3 + 19x + 16 | 274784 | G4_CONFIRMED | 101.753891034275200065576005332826610... +/- 7.7e-74 | 101.753891034275200065576005332826610... +/- 3.3e-64 | yes | yes / yes |

Agent-1 values were taken from its receipts: L3_ball.midpoint and L3_ball.radius (3.69e-64, 4.22e-64, 4.29e-64, 3.31e-64), with the stated midpoint uncertainty added.

Per curve, the receipt also holds:
- PARI `lfun(L,1,3)` lies inside my ball (`ball_contains_pari = true`).
- AFE vs PARI `lfun` at s = 1.3+0.4i and s = 0.6-0.7i: ball contains PARI, difference bound about 1e-75 to 1e-77.
- Coefficients a_n for n <= M (M = 7314, 7394, 8498, 15106): 0 mismatches against PARI `ellan`, 0 violations of |a_n| <= d(n) sqrt(n), 0 Hasse violations.
- Tail T_L about 1e-73. Aliasing bound about 1e-118. M_R bound about 6e11 to 1e12 (crude but rigorous).
- Exit code 0 for each run (recorded in each receipt). Script sha256 is the same for all four receipts.

No receipt emits CERTIFIED_NONVANISHING. That is for the owner to decide.

## Deviations (a)-(e) from agent 1

(a) Parameter choice. My r, R, N_nodes, precision and tail target were fixed in the script before the first run and not changed afterwards. My r = 0.3 differs from agent 1's 0.25. I did not run a smoke test at a different r.

(b) R. My R = 0.95, not 0.9. The NaN from Gamma(s,x) did not arise at the nodes, since they lie at Re s in [0.7, 1.3]. It did arise in a test cell whose centre lay near Re s = 0.06 and Im s = 0: Arb returned an indeterminate enclosure there. The cover code quarters any such cell and retries, so no cell is dropped.

(c) Aliasing formula. I re-derived it. The Taylor coefficients of the entire function L are c_m, and the trapezoid gives c~_3 = sum_{j>=0} c_{3+jN} r^{jN} (negative indices contribute 0). With |c_m| <= M_R R^{-m}, |c~_3 - c_3| <= M_R R^{-3} q/(1-q), q = (r/R)^N. Multiplying by 6 gives 6 M_R R^{-3} q/(1-q). This is the general-r form, and it reduces to the spec's r = 1 form. I used it as written.

(d) Tail bound. I checked the hand derivation line by line: |a_n| <= d(n) sqrt(n) <= 2n; |Gamma(z,x)| <= Gamma(Re z, x) <= 2 x^{Re z - 1} e^{-x} for Re z in [0,2], x >= 1 (proved, not numerically tested); so each AFE term is at most 4|a_n| e^{-cn}/(cn), summing to (8/c) e^{-c(M+1)}/(1-e^{-c}). Dividing by a lower bound on |G| gives the L-scale tail. The spec's "Gamma <= x^{Re s-1} e^{-x}" form was not used.

(e) a_n for n > 10^4. The bound |a_n| <= d(n) sqrt(n) for all n is a theorem (Hecke multiplicativity plus Deligne/Hasse for primes). I did not verify it beyond M, though it is checked for all n <= M (up to 15106). a_p for good primes came from my own point counts, and these match PARI `ellan` for all n <= M. a_p for the bad primes came from PARI, so those values are not independently checked.

## Not verified, or verified with a caveat

- The lower bound on |Gamma| over the disk takes the minimum of float cell endpoints and multiplies by 0.99. This step is not a pure Arb ball bound. Its margin is far larger than float error, but it is a judgement, not a machine proof.
- The root number eps = -1 came from PARI `ellrootno` (consistent with agent 1). I did not derive it.
- The tail bound (d) was checked by hand, not by machine.
- Earlier attempts: three runs crashed before any receipt (an assertion on the box bound, then a NameError at receipt-writing). Their numbers were not used. The final runs use the cover-based bounds described in the receipts.
