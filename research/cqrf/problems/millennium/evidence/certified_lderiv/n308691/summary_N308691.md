# Certified L'''(E,1) != 0 — conductor 308691 (agent A-308691)


Curve: E: y^2 + y = x^3 + 306x + 2135, a-invariants [0,0,1,306,2135].
(The sprint prompt's equation 'y^2+xy+y = ...' conflicts with its a-invariants;
 PARI confirms the a-invariant model has conductor 308691 and root number -1.)

Date: 2026-12-27. Convention: raw L'''(E,1), not divided by 3!.
Script: research/cqrf/problems/millennium/tooling/certify_n308691.py
sha256: 49697ef0a8d13a21caeb669fa192908cc1413dbf4a57965fee714077189f2ae9

## Parameters (fixed before any run)

| profile | r | R | N_nodes | prec (bits) | tail target | M (forced) |
|---|---|---|---|---|---|---|
| primary | 0.3 | 0.95 | 260 | 288 | 1e-72 | 15990 |
| repro | 0.25 | 0.9 | 320 | 320 | 1e-72 | 15990 |

Gamma bound: rigorous Arb enclosure of |1/Gamma| over the 0.02-grid cover of
[0.05,1.95] x [-0.95,0.95] (acb.rgamma; 1/Gamma entire); no float factor.

## Results

| profile | ball for L'''(1) (real part) | excludes 0 | contains PARI lfun(L,1,3) |
|---|---|---|---|
| primary | [86.221300699853478651102267498693374017641817306040512790643417257220102725 +/- 2.86e-73] | True | True |
| repro | [86.221300699853478651102267498693374017641817306040512790643417257220102725 +/- 3.47e-73] | True | True |

Overlap of the two balls: True (centre distance upper [9.7389830292897411411736712116029459830972019804734036180122798875617241604307308686511540582351e-82 +/- 4.15e-177] vs radius sum [2.6969769914405021982670271075937870009870234143390814282351461925436412477221647491045495632040e-73 +/- 1.34e-169]).
PARI lfun(L,1,3) = [86.221300699853478651102267498693374017641817306040512790643417257220102725181218594388386357577 +/- 4.95e-94] lies in both balls: True.

Coefficient integrity: a_p by own point counts for EVERY prime p <= M (bad primes
included — this removes the G4 caveat that bad-prime a_p came from PARI); a_n by
Hecke multiplicativity; 0 mismatches vs PARI ellan for all n <= M = 15990; 0 violations
of |a_n| <= d(n) sqrt(n); 0 Hasse violations. Bad-prime a_p (own = PARI): {'3': 0, '37': 1, '103': 1}.

Tail T_L upper: [9.9034362176029569240801083756101165989583293549022588029805584942071022188996074771177571697036e-73 +/- 2.42e-168]. Aliasing bound: [2.62383577109460867327362135680315848870246918346443521825656734423047439563084873662e-166 +/- 2.38e-250] (q = [9.62054675280609636927391681514525565664168936494087297707137121907424518465276583940e-179 +/- 5.70e-263]). M_R bound: [331369987984.32047719723484705034491541513469062188007954055578170229680118171010285503 +/- 3.76e-75].

## Outcome

**CERTIFIED_NONVANISHING_MACHINE_BOUNDED** — grading: machine_bounded.

Chain (owner's steps, not emitted by this script): w = ellrootno(E) = -1 (odd analytic
order); certified L'''(1) != 0 gives order <= 3, so order in {1,3}; algebraic rank 3
(machine-bounded ellrank) plus Gross-Zagier-Kolyvagin excludes order 1; hence analytic
rank 3 = algebraic rank. BSD stays OPEN. No #Sha, no order-formula claim.

## Library versions and wall times

| profile | python | python-flint | PARI | wall (s) | exit |
|---|---|---|---|---|---|
| primary | 3.14.8 | 0.9.0 | [2, 19, 1] | 1970.2 | 0 |
| repro | 3.14.8 | 0.9.0 | [2, 19, 1] | 3615.8 | 0 |

Receipts: evidence/certified_lderiv/n308691/receipt_primary_N308691.json,
receipt_repro_N308691.json, summary_N308691.json. Existing receipts untouched.
