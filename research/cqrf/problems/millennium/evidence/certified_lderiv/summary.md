# Certified L'''(E,1): summary (G1-G3)

Convention: raw third derivative L'''(E,1), not divided by 3!.

| Curve | N | Outcome | Ball for L'''(1) |
|---|---|---|---|
| y^2 = x^3 - 16x + 1 | 65428 | G3_BALL_EXCLUDES_ZERO_PENDING_G4 | [[44.178861742581283663011262423768116167653966333915248250481576313861258 +/- 4.77e-70], [44.178861742581283663011262423768116167653966333915248250481576314598982 +/- 2.24e-70]] |
| y^2 = x^3 - 13x + 4 | 66848 | G3_BALL_EXCLUDES_ZERO_PENDING_G4 | [[46.595827025034489317849361218013423018965618219997979177651035017070133 +/- 4.73e-70], [46.595827025034489317849361218013423018965618219997979177651035017914542 +/- 3.22e-70]] |
| y^2 = x^3 + 14x + 1 | 88024 | G3_BALL_EXCLUDES_ZERO_PENDING_G4 | [[45.876136439476836810212156614894550249907366219003484094203484259527118 +/- 2.71e-70], [45.876136439476836810212156614894550249907366219003484094203484260384959 +/- 1.61e-70]] |
| y^2 = x^3 + 19x + 16 | 274784 | G3_BALL_EXCLUDES_ZERO_PENDING_G4 | [[101.75389103427520006557600533282661038495704903483047120644953466112041 +/- 1.02e-69], [101.75389103427520006557600533282661038495704903483047120644953466178196 +/- 2.01e-69]] |

## Notes for the G4 agent

- Outcome in every receipt: `G3_BALL_EXCLUDES_ZERO_PENDING_G4`. Gates G0, G1, G2, G3 passed. G4 not run. `CERTIFIED_NONVANISHING` is not emitted.
- Parameters fixed for the final runs: prec 240 bits (about 72 digits; nominal 60), r = 0.25, R = 0.9, N_nodes = 320, tail target 10^-70.
- Parameter history, disclosed: a 16-node smoke run used r = 0.5 (not in the receipts). With 320 nodes and r = 0.5 the aliasing bound would be about 1e-16. r was lowered to 0.25 before the final runs, which gives aliasing about 1e-112. R was lowered from 1 to 0.9 because Arb's incomplete gamma returns NaN when the disk touches the poles of Gamma(s,x) at s = 0 and s = 2.
- Aliasing formula used: |error| <= 6 M_R R^-3 q/(1-q), q = (r/R)^N_nodes. The spec's formula is the r = 1 special case; this is the general-r version derived from c_k bounded by M_R R^-k.
- M_R is an Arb enclosure of L on the closed disk |z-1| <= 0.9. Its upper bound is about 3e41, which is loose because of ball wrapping. It only enters the aliasing term, which is about 1e-112.
- Tail: T_M = 8 (sqrt N / 2pi) e^{-c(M+1)}/(1-e^{-c}), c = 2pi/sqrt N, with M chosen so T_M < 10^-70. Uses |a_n| <= d(n) sqrt(n), Gamma(a,x) <= 2 x^(a-1) e^-x for a in [0,2], x >= 1.
- The first full run's G3 PARI comparison was wrong: it compared against a float, so it reported ball_contains_pari = False although the ball contains the PARI value. The script was fixed to compare exact Arb values, and all four curves were rerun. The receipts here are from the fixed run.
- The 3! convention: the ball is for the raw L'''(E,1), which equals PARI ellanalyticrank's second output. Nothing is divided by 3!. The grid's 3! division is an open point in the spec (section 6, item 2) and is not settled here.
