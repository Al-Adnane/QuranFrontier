# Receipt U-2 — the u = 2 before/after counterexample

## What this is / is not

A one-command reproducible counterexample for the instrument's non-minimal-model defect: the stored short model at u = 2 returns a leading-coefficient quotient of 2 through the survey's own path, and 1 after dividing by u. This is a receipt about the instrument, never about the BSD conjecture; the ledger status is unchanged (BSD OPEN).

## Inputs

| input | value |
|---|---|
| git commit | 7d934484b4a2c985781302fd50a194ed132104bb |
| PARI/GP | 2.19.1 (realprecision 80) |
| Arb working precision | 192 bits |
| python-flint | 0.9.0 |
| python | 3.14.8 |
| digest algorithm | sha256 |
| repro stdout sha256 | 5d6dd479303a46efee4fc9976d93a13a46d76e556519a8785f6daea8b0e0093a |

## BEFORE — the survey path's own quotient

| curve | status | N | v | u | delta | before | rational square |
|---|---|---|---|---|---|---|---|
| (-11,6) | PLATED | 17 | [2,-1,1,4] | 2 | 69632 | [2.00000000000000000000000000000000000000000000000000 +/- 4.95e-51] | none |
| (13,14) | PLATED | 55 | [2,-1,1,0] | 2 | -225280 | [2.00000000000000000000000000000000000000000000000000 +/- 1.35e-51] | none |
| (-1,0) | STAMPED | 32 | [1,0,0,0] | 1 | 64 | [1.00000000000000000000000000000000000000000000000000 +/- 2.06e-51] | 1/1 |
| (0,1) | STAMPED | 36 | [1,0,0,0] | 1 | -432 | [1.00000000000000000000000000000000000000000000000000 +/- 2.06e-51] | 1/1 |

## WITNESS — PARI ellglobalred and ellbsd

| curve | rank | tors | c | L | ellbsd | L/ellbsd |
|---|---|---|---|---|---|---|
| (-11,6) | 0 | 4 | 1 | 0.38676993838778004330239475124323592948261476773976842013372072279263308862662892 | 0.38676993838778004330239475124323592948261476773976842013372072279263308862662892 | [1.00000000000000000000000000000000000000000000000000000000 +/- 4.07e-59] |
| (13,14) | 0 | 2 | 1 | 1.0286698561781890848667440250291516923920739641734411087239030516450536529151566 | 1.0286698561781890848667440250291516923920739641734411087239030516450536529151566 | [1.00000000000000000000000000000000000000000000000000000000 +/- 2.64e-58] |
| (-1,0) | 0 | 4 | 2 | 0.65551438857302995261620989747277985342068873785790579070420542595019764676760356 | 0.65551438857302995261620989747277985342068873785790579070420542595019764676760356 | [1.00000000000000000000000000000000000000000000000000000000 +/- 7.13e-59] |
| (0,1) | 0 | 6 | 6 | 0.70109105266272713058750953952514706773151110271199304809099699353814238299090165 | 0.70109105266272713058750953952514706773151110271199304809099699353814238299090165 | [1.00000000000000000000000000000000000000000000000000000000 +/- 1.20e-58] |

## MECHANISM — u * Omega_ours = ellbsd * t^2 / c

Under the change of variables to the minimal model dx/(2y) picks up 1/u, so the stored period is the minimal period over u and the quotient — which divides by the period — returns u * Sha_true. PARI's ellbsd is the minimal model's period times the Tamagawa product over the torsion squared (#Sha cancels in its definition), so u * Omega_ours must equal ellbsd * t^2 / c. Cross-tool: Arb period against PARI ellbsd.

| curve | u * Omega_ours | ellbsd * t^2 / c | abs diff | bound |
|---|---|---|---|---|
| (-11,6) | [6.1883190142044806928383160198917748717218362838363 +/- 2.06e-50] | [6.18831901420448069283831601989177487172183628383629472214 +/- 4.72e-58] | [+/- 1.53e-50] | 1e-45 * (u * Omega_ours) |
| (13,14) | [4.11467942471275633946697610011660676956829585669376 +/- 7.19e-51] | [4.11467942471275633946697610011660676956829585669376443490 +/- 4.39e-57] | [+/- 2.76e-51] | 1e-45 * (u * Omega_ours) |
| (-1,0) | [5.2441151085842396209296791797822388273655099028632 +/- 5.71e-50] | [5.24411510858423962092967917978223882736550990286324632563 +/- 4.02e-57] | [+/- 1.08e-50] | 1e-45 * (u * Omega_ours) |
| (0,1) | [4.2065463159763627835250572371508824063890666162720 +/- 5.04e-50] | [4.20654631597636278352505723715088240638906661627195828855 +/- 4.53e-57] | [+/- 8.61e-51] | 1e-45 * (u * Omega_ours) |

## AFTER — before / u

| curve | after | abs(after - 1) | bound |
|---|---|---|---|
| (-11,6) | [1.00000000000000000000000000000000000000000000000000 +/- 2.48e-51] | [+/- 2.48e-51] | 1e-45 |
| (13,14) | [1.000000000000000000000000000000000000000000000000000 +/- 6.71e-52] | [+/- 6.71e-52] | 1e-45 |
| (-1,0) | [1.00000000000000000000000000000000000000000000000000 +/- 2.06e-51] | [+/- 2.06e-51] | 1e-45 |
| (0,1) | [1.00000000000000000000000000000000000000000000000000 +/- 2.06e-51] | [+/- 2.06e-51] | 1e-45 |

## CLAIM GRADES

| claim | grade | evidence |
|---|---|---|
| The value 2 cannot be #Sha(E/Q) | cited | Cassels' theorem: a finite #Sha is a perfect square, and 2 is not one; literature, not re-proved here |
| The stored model is non-minimal at u = 2: v = [2,-1,1,4], delta = 69632 (= 4096*N) | machine_bounded | PARI ellglobalred on the four named curves — bounded, not general; the exact v vector is the witness |
| dx/(2y) picks up 1/u under the model change | hand_proof | two-line algebra; never machine-checked |
| before = 2, after = 1 +/- ball | measured | repro run, Arb enclosures, quoted via _fmt |
| the two routes agree | measured | numerical agreement at stated balls; agreement, not independence |
| BSD itself | assumption | status OPEN; never claimed by this receipt |

## NOT_CHECKED

- #Sha itself is never computed — the quotient is a prediction under the conjecture.
- The L-value is PARI in both routes; no independent L implementation ran here (axis blocked: no second toolchain installed).
- Tamagawa product, torsion order and rank are PARI single-source.
- General u > 2 models (u = 3 needs |a| >= 81, outside every surveyed radius).
- Any statement about the truth of BSD.

## REPRODUCE

`python3.14 research/cqrf/problems/millennium/tooling/receipt_repro.py`

## SCOPE — doesNotEstablish

- Agreement, not independence: both routes consume PARI's L-value, Tamagawa product, torsion and rank; only the period is cross-tool (Arb vs PARI). #Sha is not computed — the quotient is a prediction under the conjecture. The defect is exhibited on four named curves only. Nothing here is evidence about the truth of BSD: the ledger status is unchanged (BSD OPEN).
