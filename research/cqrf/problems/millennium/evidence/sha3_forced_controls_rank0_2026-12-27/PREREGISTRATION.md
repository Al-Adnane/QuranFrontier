# Preregistration: forced controls, rank-0 arm (2026-12-27)

Written before any analytic-Sha or descent computation for this arm. BSD stays OPEN. The oracle (analytic Sha) is BSD-conditional.

Authority: the owner approved `specs/SHA3_FORCED_CONTROLS_SPEC_2026-12-27.md` and the rank-0 arm in chat on 2026-12-27 ("yes, approve the forced-controls spec and run the rank-0 arm").

## Candidates
75 pairs (a1, a3), Tate form y^2 + a1 xy + a3 y = x^3, T = (0,0), from `work/rank0_pairs.tsv` (sha256 recorded in `HASHES.txt` below): all with t = -5, root number +1, conductor in [584,430, 98,408,310], and PARI `ellrank` bounds 0 to 0, taken from the generation output of `../sha3_forced_controls_spec_probe_2026-12-27/run/work/gen/out_*.tsv` (rows with status rank_lt2). The rank is re-certified here: `ellrank` bounds 0 to 0 must be reproduced, and L(E,1) must be non-zero numerically (analytic rank 0, hence rank 0 by Kolyvagin and the Gross-Zagier theorem with modularity). A curve failing either check is reported and excluded.

## Prediction fixed in advance (forced)
r = 0 and |t| = 5 give dim Sel^phi + dim Sel^phihat >= 5 and r + 1 = 1, so excess e >= 4: dim Sha(E)[phi] + dim Sha(E')[phihat] >= 4, i.e. Sha of order at least 81 on E or E'. The descent must return e >= 4 on every certified curve.

## Oracle (BSD-conditional)
For each curve, on minimal models of E and E' = E/<T>: Sha_an = L(1) / ellbsd(E_min) (rank 0: regulator 1; `ellbsd` includes the torsion factor, checked on a rank-0 curve with known Sha before use). Resolved if within 1e-10 of an integer and a perfect square. The formula is validated on named curves (11a1: 1; 1638j3: 9) before the run and the validation output is stored.

## Criteria
- C1: every certified curve is forced; descent without error; e >= 4.
- C2: for every resolved oracle row, v3(Sha_an(E) * Sha_an(E')) = e. A mismatch is reported as a conflict between sources, not explained away.
- C3: parity, rank-parity and local-span checks hold; frozen-code hashes unchanged.
- Reporting: separate table; nothing enters the rank-2 detection counts; unresolved oracle rows listed with the reason.

## Frozen code
`frozen_code/sha3_isogeny_descent.py` sha256 prefix 6d8b48e0, `frozen_code/sha3_family_run.py` prefix 775ba9ba (byte copies of the family-run files).

## Budget
4 h wall time, 2 GB disk, 6 workers; stop if free disk is below 3 GB.
