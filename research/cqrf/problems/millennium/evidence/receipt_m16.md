# Occlusion receipt M-16 — (−16,16), the compositional case

## What this is / is not

A receipt about the instrument's occlusion behavior on one named curve: at u = 2 AND index = 3 the leading-coefficient quotient comes back as 2/9, which is not a rational square, so the survey's bucket routing never runs its index diagnosis on the curve. It is never about the BSD conjecture; the ledger status is unchanged (BSD OPEN).

## Inputs

| input | value |
|---|---|
| git commit | 7d934484b4a2c985781302fd50a194ed132104bb |
| PARI/GP | 2.19.1 (realprecision 80) |
| Arb working precision | 192 bits |
| python-flint | 0.9.0 |
| python | 3.14.8 |
| digest algorithm | sha256 |
| repro stdout sha256 | c2382ad4a9880ba81fae2210aa527d3123f6f00b67042bb17c0b6529b5c49f30 |

## GRADED NUMBERS

| quantity | value | grade |
|---|---|---|
| N, v, u, delta (one named curve) | N = 37, v = [2,0,0,4], u = 2, delta = 151552 = 4096*N; delta/u^12 = 37 | machine_bounded |
| tam, tors, rank = upper = analytic | 1, 1, 1 | machine_bounded |
| Omega_ours (2 components) | [2.99345864623195962983200997945250817779758379137013 +/- 7.18e-51] | machine_bounded |
| before (returned basis) | [0.222222222222222222222222222222222222222222222222222 +/- 5.33e-52] = 2/9, not a rational square | machine_bounded |
| ÷u | [0.111111111111111111111111111111111111111111111111111 +/- 2.67e-52] = 1/9 = (1/3)^2 | machine_bounded |
| diagnosed basis (Q = [0,4]) | [2.00000000000000000000000000000000000000000000000000 +/- 6.80e-51] = 2, not a rational square | machine_bounded |
| joint (diagnosed ÷ u) | [1.00000000000000000000000000000000000000000000000000 +/- 3.41e-51] = 1 = (1/1)^2 | machine_bounded |
| h(P)/h(Q) (GP height ratio) | 9.0000000000000000000000000000000000000000000000000000000000000000000000000000000 | machine_bounded |
| regulator ratio returned/diagnosed | [9.00000000000000000000000000000000000000000000000000000000 +/- 5.89e-57] | machine_bounded |
| L/ellbsd = h(Q) | [0.0511114082399688402358860997569420216095382022808529642492 +/- 4.66e-59] = 0.051111408239968840235886099756942021609538202280852964249242761521097051665601926 (PARI vs PARI) | machine_bounded |
| mechanism abs(2*Omega − ellbsd*t^2/c) | [+/- 8.38e-51] <= 1e-49*value (Arb vs PARI) | machine_bounded |
| consistency abs(L/ellbsd − h(Q)) | [+/- 4.36e-59] <= 1e-55 (PARI vs PARI) | machine_bounded |
| T1 midpoint shift | 0.000E-48, balls overlap | measured |

## THE LADDER (the shadowing matrix)

| repair applied | value | what a single-layer detector sees |
|---|---|---|
| none (before) | [0.222222222222222222222222222222222222222222222222222 +/- 5.33e-52] = 2/9, not a rational square | routed to not_a_square — the survey's index diagnosis never runs on this curve |
| ÷u only | [0.111111111111111111111111111111111111111111111111111 +/- 2.67e-52] = 1/9 = (1/3)^2 | the same rational a pure-index repair emits — center-equal, a pipeline keyed on a square with denominator 3 cannot tell them apart |
| diagnose only | [2.00000000000000000000000000000000000000000000000000 +/- 6.80e-51] = 2 | the same value the pure-u defect class reports — a u-only pipeline sees its own known class |
| joint | [1.00000000000000000000000000000000000000000000000000 +/- 3.41e-51] = 1 = (1/1)^2 | only the joint lands on 1 |

## CLASSIFICATION (T1–T3)

- T1 precision-sensitive — no. Two axes: (Arb 192, GP 80) [0.222222222222222222222222222222222222222222222222222 +/- 5.33e-52] and (Arb 384, GP 160) [0.222222222222222222222222222222222222222222222222222 +/- 5.33e-52]; midpoint shift 0.000E-48, balls overlap → value invariant. degenerate: true — composition-locked values pass T1 by design; it only screens drift. The known precision-sensitive instance stays quarantined as the contrast case: str(arb) at python-flint's 53-bit default renders a 1e-57 ball with a 3.4e-15 radius; it evaporates under _fmt.
- T2 composition-locked — yes. Neither single-layer repair lands on 1: ÷u-only gives 1/9 (the other class's raw signature) and diagnose-only gives 2 (the other class's raw signature); only the joint gives 1. degenerate: false — O(1) power against clean, pure-u and pure-index classes.
- T3 missing-witness — not triggered: the diagnosis found Q = [0,4] with 3Q = -P as an exact coordinate equality. If it had not, the receipt would refuse typed SILENT with a provenance cap instead of classifying.
- Verdict: composition-locked; one precision-sensitive instance quarantined (the display artifact), no missing-witness case.

## REFUSAL PAYLOAD

`type: UNMODELED` — attached at emission; every refused claim carries a `grade_cap`.

| refused claim | grade_cap | why |
|---|---|---|
| #Sha(E/Q) = 1 | assumption | the joint correction equals 1 within its ball under the assumption that Q generates E(Q)/tors; a further index-3 enlargement fits the same measured inputs with #Sha = 9 (quotient 9, also a square). Not computed, not established. |
| independent confirmation | measured | L, ellbsd, ellrank and ellheight are single-source PARI 2.19.1; only the period is cross-tool (Arb vs PARI). |
| index = 3 (unqualified) | machine_bounded | exact in the Q-direction only (3Q = -P as a coordinate equality); the global generation claim stays assumption. |

Emits instead: the graded number table, the classification, doesNotEstablish, NOT_CHECKED.

## CLAIM GRADES

| claim | grade | evidence |
|---|---|---|
| N = 37, v = [2,0,0,4], delta = 151552 = 4096*N, tam = 1, tors = 1, rank = 1 (one named curve) | machine_bounded | PARI ellglobalred/elltors/ellrank/ellanalyticrank on (-16,16); exact integer delta arithmetic — bounded, not general |
| Omega, before = 2/9, ÷u = 1/9, diagnosed = 2, joint = 1 (enclosed) | machine_bounded | Arb enclosures via _fmt from this run; the four ladder values |
| 3Q = -P exact; height and regulator ratios = 9 | machine_bounded | GP exact coordinate equality and ellheight, single-source PARI |
| 2*Omega = ellbsd*t^2/c within [+/- 8.38e-51] | machine_bounded | cross-tool: Arb period against PARI ellbsd; #Sha cancels in ellbsd's definition, so this assumes no conjecture |
| T1 value-invariance (shift 0.000E-48); the joint correction = [1.00000000000000000000000000000000000000000000000000 +/- 3.41e-51] | measured | two precision axes, balls overlap; an assembly, never a claim about #Sha |
| 2/9 cannot be #Sha(E/Q) | cited | Cassels: a finite #Sha is a perfect square, and 2/9 is not even an integer; literature, not re-proved here |
| dx/(2y) picks up 1/u | hand_proof | two-line algebra; never machine-checked |
| Q generates E(Q)/tors; index = 3 globally | assumption | explicitly not established — a further index-3 fits the same measured inputs with #Sha = 9 (quotient 9, also a square) |
| BSD itself | assumption | status OPEN; never claimed by this receipt |

## doesNotEstablish

#Sha is never computed; the ladder is an assembly, and the generation assumption is exactly what refuses the "#Sha = 1" reading. Route independence: only the period is cross-tool; the L-value is PARI in both routes. BSD; the ledger status is unchanged (BSD OPEN). Anything beyond this one curve (N = 37, one model, one family member).

## NOT_CHECKED

- Whether Q' = Q/3 exists in E(Q): the diagnosis scans integral points |x| <= 20000 only; a non-integral or larger generator is not excluded.
- #Sha by descent; an independent L-value computation (blocked: no second toolchain installed).
- The other five R=20 non-squares (separate decision; not in this receipt).
- Tamagawa product, torsion, rank: PARI single-source.

## REPRODUCE

`python3.14 research/cqrf/problems/millennium/tooling/occlusion_repro.py`

## SCOPE

A receipt about the instrument on one named curve; it is not evidence about the truth of BSD. The ledger status is unchanged (BSD OPEN).
