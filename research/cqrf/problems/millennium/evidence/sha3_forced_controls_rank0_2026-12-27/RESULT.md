# Forced controls: rank-0 arm (blind) and rank-2 oracle rerun (2026-12-27)

Status: machine-bounded, internal. BSD remains OPEN. The oracle (analytic Sha) is BSD-conditional. Forced controls test the arithmetic and inputs of the descent, not detection; they are reported separately and add nothing to the 17 rank-2 detection controls. Approved by the owner in chat on 2026-12-27 ("yes, approve the forced-controls spec and run the rank-0 arm"); spec: `specs/SHA3_FORCED_CONTROLS_SPEC_2026-12-27.md`.

## Rank-0 arm (this folder), preregistered and blind
- Candidates: 75 pairs (a1, a3), t = -5, root number +1, conductor 584,430 to 98,408,310, `ellrank` bounds 0 to 0 (from the generation output of the earlier probe, `../sha3_forced_controls_spec_probe_2026-12-27/run/work/gen/`). `PREREGISTRATION.md` (sha256 24eff13b...) written 21:20 UTC; oracle hash recorded 21:23:37 UTC (`ORACLE_SHA256`); descent started after (21:23:54 UTC). Frozen code hashes 6d8b48e0 and 775ba9ba unchanged (`HASHES.txt`).
- Oracle (`scripts/oracle0.gp`): Sha_an = L(E_min, 1) / ellbsd(E_min). Validated first on 11a1 (1), 14a1 (1), 1638j3, 1953g3, 2366d1 (9 each; `logs/validate.out`). Result on all 75: rank 0 certified (`ellrank` 0 to 0 on E and E', L(E,1) non-zero), Sha_an(E) = 1, Sha_an(E') = 81, v3(product) = 4. No unresolved rows.
- Descent (`results.jsonl`, 75 rows, 0 errors): every curve has (dim Sel^phi, dim Sel^phihat) = (0, 5), t = -5, excess 4.
- C1: PASS 75/75 (e >= |t| - (r + 1) = 4). C2: PASS 75/75 (e = v3(Sha_an(E) Sha_an(E')) = 4). C3: PASS 75/75 (parity, rank parity, local spans).
- Reading: Sel^phi = 0 gives Sha(E)[phi] = 0, so Sha(E')[phihat] has dimension 4 over F_3 on every curve, order 81, matching Sha_an(E') = 81. For analytic rank 0, Sha is finite by Kolyvagin's theorem (known, not new). One curve (r0_8_95550) has torsion Z/6; the others Z/3.

## Rank-2 arm: oracle rerun (`../sha3_forced_controls_rank2_oracle_2026-12-27/`), NOT blind
- 43 curves with rank certified 2, t = -5, from the earlier probe (descent excess 2 on 43/43, verified from `run/results.jsonl`). The earlier oracle failed on all 43 with e_DOMAIN because its input file passed [label, [a3, N], gens] instead of [label, [a1, a3], gens]; the failure was an input-column error, not a conductor limit.
- Rerun with the correct inputs and the unchanged rank-2 `oracle_worker.gp`: all 43 resolved, Sha_an(E) = 1, Sha_an(E') = 9, two saturated generators on each side, v3(product) = 2 = excess. C2: PASS 43/43, but post hoc, because the descent results existed before the oracle ran.

## Limits
- One regime only: t = -5 on every curve (no t = +5, no |t| >= 7 found in the probe boxes). Sha sits on the E' side on all 118.
- The oracle and the descent both rely on PARI for Tamagawa numbers, so C2 checks the L-value and period side independently, not PARI's local data.
- 118 candidates in total; the box coverage is stated in the probe README.
- Not a claim about the 3,827-curve family; not a BSD claim; not in the paper.

## Files
`PREREGISTRATION.md`, `candidates.tsv`, `oracle.jsonl`, `ORACLE_SHA256`, `results.jsonl`, `comparison.json`, `scripts/` (oracle0.gp, oracle_run.gp, validate.gp, compare0.py), `frozen_code/`, `logs/`, `work/`, `HASHES.txt`, `SHA256SUMS`.
