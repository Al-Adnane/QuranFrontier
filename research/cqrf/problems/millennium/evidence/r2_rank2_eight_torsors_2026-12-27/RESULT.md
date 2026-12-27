# Explicit 3-coverings for the 8 remaining Sha rank-2 controls (2026-12-27)

Status: additive, machine-bounded evidence; BSD remains OPEN. No #Sha cardinality claim;
analytic Sha values are BSD-conditional and not used here.

## Side/t assignments (recovered from queue artifacts, not guessed)

| label | a=[a1,0,a3,0,0] | t | side | dim Sel | source |
|---|---|---|---|---|---|
| r2_159_449 | [159,0,449,0,0] | 3 | phi | 4 | part1 oracle.jsonl |
| r2_155_1331 | [155,0,1331,0,0] | 3 | phi | 4 | part2 oracle.jsonl |
| r2_174_1009 | [174,0,1009,0,0] | 3 | phi | 4 | part2 oracle.jsonl |
| r2_20_910 | [20,0,910,0,0] | -3 | phihat | 4 | part2 oracle.jsonl |
| r2_50_780 | [50,0,780,0,0] | -3 | phihat | 4 | part2 oracle.jsonl |
| r2_25_1740 | [25,0,1740,0,0] | -3 | phihat | 4 | part2 oracle.jsonl |
| r2_52_1980 | [52,0,1980,0,0] | -3 | phihat | 4 | part2 oracle.jsonl |
| r2_24_1365 | [24,0,1365,0,0] | -3 | phihat | 4 | part2 oracle.jsonl |

## Method

phi-hat side: for class representative m | a3, the plane cubic
  m X^3 + Y^3 + (a3/m) Z^3 - a1 X Y Z = 0
has Jacobian E' (verified via EllipticCurve_from_cubic on the trivial cubic).
Smooth F_p points at all S primes give Q_p points by Hensel; all other primes by Hasse-Weil.

phi side: r2_124_239 minus-part torsor model (Sel^phi in H^1(Q,E[phi]) = minus part of K*/K*^3, K=Q(zeta_3)).
Embed E by L(O+T+2T), diagonalise translation by T over K, twist to get Q-cubic.

## Results — complete (4/8)

### r2_20_910 (phihat, t=-3, Jacobian = E')
- class reps tested: [2, 5, 7, 13], all locally soluble at every p in S={2,3,5,7,13,1657}
- Jacobian OK: True

### r2_50_780 (phihat, t=-3, Jacobian = E')
- class reps tested: [2, 3, 5, 13], all locally soluble at every p in S={2,3,5,13,5197}
- Jacobian OK: True

### r2_25_1740 (phihat, t=-3, Jacobian = E')
- class reps tested: [2, 3, 5, 29], all locally soluble at every p in S={2,3,5,29,6271}
- Jacobian OK: True

### r2_52_1980 (phihat, t=-3, Jacobian = E')
- class reps tested: [2, 3, 5, 11], all locally soluble at every p in S={2,3,5,11,21787}
- Jacobian OK: True

## Results — blocked (4/8)

### r2_24_1365 (phihat, t=-3, Jacobian = E')
- a1=24 ≡ 0 (mod 3) AND 3 | a3=1365 → Hesse-form cubic degenerate mod 3: every partial
  derivative vanishes mod 3 for all divisors m of a3. No smooth F_3 point exists for any m.
- Blocker: requires a different cubic model (general Cassels-Fisher construction not relying on Hesse form).

### r2_159_449 (phi, t=3, Jacobian = E with mu=9)
- K-values from phi_side_classes.jsonl: u=zeta (exps [1,0,0,0], n=1), u=-14-21*zeta (exps [0,1,0,0], n=7)
- Cubics built:
  - C1: -4007556 X^3 + 477 X s^2 + s^3 - 477 X s t + 3 s^2 t + 477 X t^2 - 6 s t^2 + t^3
  - C2: -572508 X^3 + 477 X s^2 + s^3 - 477 X s t - 15 s^2 t + 477 X t^2 + 12 s t^2 + t^3
- Jacobian verified: c4(J)=9^4·c4(E), c6(J)=9^6·c6(E), mu=9 → Jac ≅ E over Q
- Local solubility: p=3 is DEGENERATE (a1=159≡0 mod 3 → all partials vanish mod 3). All other S primes OK.
- Blocker: requires a non-degenerate cubic model mod 3.

### r2_155_1331 (phi, t=3)
- a1=155 ≡ 2 (mod 3) → Hesse-form construction should work.
- Blocker: requires explicit minus-part K(S,3) classes (not pre-computed). Need minus-part Selmer
  group computation over K=Q(zeta_3).

### r2_174_1009 (phi, t=3)
- a1=174 ≡ 0 (mod 3) → Hesse form degenerate mod 3.
- Blocker: both the mod-3 degeneracy AND missing K-values.

## Coverage

- Complete: r2_20_910, r2_50_780, r2_25_1740, r2_52_1980 → 4/8
- Blocked: r2_24_1365, r2_159_449, r2_155_1331, r2_174_1009 → 4/8
- Combined with r2_rank2_seven_torsors_2026-12-27 (7 curves) and sha3_torsor_r2_124_239_2026-12-27 (1 curve):
  7 + 1 + 4 = 12/17 torsors have explicit locally soluble coverings.

## Files

- `r2_eight_torsors_compute.py` — computation script
- `verification.json` — full data (cubics, points, Jacobian, digests)
- `SHA256SUMS` — file integrity
- This report.

## UPDATE 2026-12-27 (later workstreams)

The blocked statuses above were superseded:
- `r2_24_1365`: the p=3 issue is resolved by the p-adic tree/local-solubility check; `out/phi_hat_torsors.jsonl` records `all_ok: true`.
- `r2_159_449`: cubics/Jacobian were correct; explicit Q3 points satisfy Hensel (`v3(F)=9>2*4`, `5>2*2`); see `sha3_torsor_r2_159_449_2026-12-27/`.
- `r2_155_1331`, `r2_174_1009`: completed in `sha3_torsor_r2_155_1331_2026-12-27/` and `sha3_torsor_r2_174_1009_2026-12-27/`.
- Authoritative inventory: `TORSOR_CONSOLIDATION_2026-12-27.md`; all 17 positives now have torsor coverage.
