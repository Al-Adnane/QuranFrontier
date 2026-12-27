# Positive-rank controls for the 3-isogeny descent (2026-12-27)

Purpose: test that the descent detects a nonzero Sha[3] at positive rank, not only at rank 0. Machine-bounded; BSD remains OPEN.

## Selection
From Cremona's `allbigsha` table (analytic Sha > 1, conductor < 500000): every curve with rank 1, torsion order divisible by 3, and 3 | analytic Sha. There are exactly 28; all have analytic Sha = 9. There are none of rank >= 2, so this is the highest rank available in the table. Labels: `control_labels.tsv`; models, 3-torsion point, rank, generators, root number from PARI elldata: `control_list.gp` -> `control_list.tsv`.

## Method
`tooling/sha3_family_run.py` with `tooling/sha3_isogeny_descent.py`, both byte-identical to the family run (sha256 6d8b48e0... and 775ba9ba..., as in `../sha3_family_2026-12-27/INPUT_SHA256SUMS`). No parameter changed. Six workers, 12 s wall time, `run.log` ends FINISHED, EXIT=0.

## Result (`results.jsonl`)
28 / 28 curves: excess = 2, no errors, the parity check holds, and every local span meets the Schaefer formula.

| Selmer split (dim Sel^phihat, dim Sel^phi) | curves | what the descent alone gives |
|---|---|---|
| (0, 4) | 17 | Sha(E')[phihat] = 0 and Sha(E)[phi] = (Z/3)^2, so Sha(E)[3] = (Z/3)^2 exactly, the 3-part predicted by analytic Sha = 9 |
| (1, 3) | 11 | dim Sha(E)[phi] + dim Sha(E')[phihat] = 2, so 1 <= dim Sha(E)[3] <= 2. If Sha(E)[3^inf] is finite, the Cassels-Tate pairing is alternating and #Sha(E)[3^inf] is a square, so dim Sha(E)[3] = 2. |

Full table:

| curve | rank | Sha_an | dim Sel^phihat | dim Sel^phi | excess |
|---|---|---|---|---|---|
| 46683w1 | 1 | 9 | 0 | 4 | 2 |
| 63973e1 | 1 | 9 | 0 | 4 | 2 |
| 79443l3 | 1 | 9 | 0 | 4 | 2 |
| 87381h3 | 1 | 9 | 0 | 4 | 2 |
| 130851g3 | 1 | 9 | 0 | 4 | 2 |
| 143507c1 | 1 | 9 | 1 | 3 | 2 |
| 148239e2 | 1 | 9 | 1 | 3 | 2 |
| 160398z3 | 1 | 9 | 0 | 4 | 2 |
| 164619c2 | 1 | 9 | 0 | 4 | 2 |
| 208754s1 | 1 | 9 | 0 | 4 | 2 |
| 211302bs2 | 1 | 9 | 0 | 4 | 2 |
| 262171a1 | 1 | 9 | 0 | 4 | 2 |
| 265734l1 | 1 | 9 | 0 | 4 | 2 |
| 296478o3 | 1 | 9 | 1 | 3 | 2 |
| 329238n1 | 1 | 9 | 0 | 4 | 2 |
| 333333u3 | 1 | 9 | 0 | 4 | 2 |
| 341677d1 | 1 | 9 | 1 | 3 | 2 |
| 344043j3 | 1 | 9 | 1 | 3 | 2 |
| 344043k2 | 1 | 9 | 1 | 3 | 2 |
| 385658j1 | 1 | 9 | 1 | 3 | 2 |
| 395343g3 | 1 | 9 | 1 | 3 | 2 |
| 395343h2 | 1 | 9 | 1 | 3 | 2 |
| 426573d1 | 1 | 9 | 0 | 4 | 2 |
| 439166a1 | 1 | 9 | 0 | 4 | 2 |
| 446823g1 | 1 | 9 | 0 | 4 | 2 |
| 453663j2 | 1 | 9 | 1 | 3 | 2 |
| 466830w1 | 1 | 9 | 0 | 4 | 2 |
| 468198e2 | 1 | 9 | 1 | 3 | 2 |

## Reading
- The descent detects nonzero Sha[3] at rank 1 in every case where the table predicts it (28 / 28), and its excess matches the 3-adic valuation of analytic Sha (v3(9) = 2) every time. With the five rank-0 controls, the method is now tested on 33 curves with 3 | Sha_an, and on no curve did it miss.
- Remaining gap: no rank >= 2 curve with 3 | Sha_an exists below conductor 500000, so detection at rank >= 2 is still untested. Closing it needs curves beyond the tables (a separate search, not yet specified).
- Ranks are from Cremona's tables; the root-number parity check passed on all 28.

## Correction (2026-12-27): all 28 controls are proved by the descent
The (1, 3) row above said dim Sha(E)[3] = 2 needs Cassels–Tate. It does not. For each of the 11 curves, a rational point gives a nonzero class in the 1-dimensional Sel^phihat: for 8 of them alpha(T) = 1/A3 is not a cube, and for 3 of them a generator's y-class is not a cube (`paper/checks/alpha_T_check.gp`, `.out`). So E(Q)/phihat E'(Q) fills Sel^phihat, Sha(E')[phihat] = 0, and Sha(E)[3] = Sha(E)[phi] = (Z/3)^2. All 28 rank-1 controls are therefore proved by the descent alone, with no finiteness assumption.
Rank-0 note: for ctrl_5514a2 the split is (dim Sel^phihat, dim Sel^phi) = (3, 0). The descent there proves Sha(E')[phihat] = (Z/3)^2 on the isogenous curve, not a statement about Sha(E)[3]. The method detects 3-torsion in Sha of E or of E'.
Independent direct check: agent E rebuilt both Selmer groups over Q(zeta_3) without Cassels' formula, Schaefer's lemma or Tamagawa numbers, and matched all 28 (`../sha3_repro_2026-12-27/REPRO_RESULT.md`).
