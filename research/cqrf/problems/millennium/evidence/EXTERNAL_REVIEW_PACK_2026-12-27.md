# External review pack — 3-isogeny family note (2026-12-27)

Internal; not yet externally reviewed. **BSD remains OPEN.** This pack lists the
claim, the load-bearing inputs, the reproducible evidence, and the questions a reviewer
should check. It does not assert external verification.

## Main claim to review

For the 3,827 Cremona curves of conductor `< 500,000` with rank >= 2 and a rational point
`T` of order 3 (3,811 rank 2, 16 rank 3; 3,563 isogeny classes), the 3-isogeny descent
gives `excess = dim Sel^phi(E) + dim Sel^phihat(E') - (r+1) = 0`, hence
`Sha(E)[3] = Sha(E')[3] = 0`. Machine-bounded and conditional on the cited lemmas,
rank certificates, and PARI/GP + Sage correctness. It does not prove finiteness of Sha,
`#Sha = 1`, or BSD.

## Reviewer checklist / load-bearing items

1. **Schaefer local formula** (`Lemma 3.8`; revised Lemma 3.10 for the real place):
   local image dimensions and the Tamagawa/scaling formula.
2. **Cassels' Selmer ratio** (cited via DD2011 Thm 5.2 / Weiss–Zou eq. (1.1)):
   orientation and product over all places.
3. **Exact-sequence squeeze**: excess 0 implies both `Sha[3]` groups vanish without
   Cassels–Tate or finiteness (proof in `specs/SHA3_P3_PROOF_2026-12-27.md`).
4. **Ranks**: table ranks + PARI `ellrank` (`rank_check/`, 3,827/3,827 lower=upper=table);
   only rank lower bound is needed for the squeeze.
5. **Local computational inputs at p=3**: Sage cross-check of `c_3`, `phi'(0)`,
   Kodaira types (`p3_check/`; 0 mismatches).
6. **Direct Selmer rebuild**: `sel_phi_direct.py` over `Q(zeta_3)` matched all 3,827
   family curves, 0 mismatches/errors/incomplete (`sha3_direct_selmer_full_2026-12-27/`).
   Still PARI/rank-dependent; independent of Cassels/Schaefer/Tamagawa/scaling.
7. **Novelty/prior work**: Miller published Theorem 8.2 is rank <= 1; Weiss–Zou does not
   cover family curves; memo 22 and paper §2.
8. **Out-of-family rank-2 calibration** (`sha3_rank2_controls_2026-12-27/`): 10/10 oracle
   positives excess 2 directly verified; 5,384 true negatives; 0 misses/false positives;
   explicit Selmer classes in `direct_selmer/`. BSD-conditional oracle, calibration only;
   the note was not changed under spec decision 7.
9. **Caveats**: `mtime`/manifest; one rank-2 control uses PARI rank certificate because
   mwrank stalled; no torsor equations constructed for the 10 excess-2 curves; no Sha
   finiteness.

## Evidence map

- Paper: `paper/sha3_family_note.tex` and `paper/sha3_family_note.pdf`
  (PDF rebuilt 2026-12-27 13:52 UTC); `paper/NUMBERS.md`, `paper/CITATION_CHECK.md`.
- Family result: `evidence/sha3_family_2026-12-27/FAMILY_RESULT.md`, `results.jsonl`,
  `summary.txt`, `rank_check/`, `p3_check/`.
- Direct Selmer: `evidence/sha3_direct_selmer_full_2026-12-27/RESULT.md`,
  `comparison.json`, `results.jsonl`.
- Hardening/repro: `evidence/sha3_code_hardening_2026-12-27/`,
  `evidence/sha3_repro_2026-12-27/`.
- Rank-2 calibration: `evidence/sha3_rank2_controls_2026-12-27/RESULT.md` and
  `direct_selmer/RESULT.md`.
- E5 local certificate: `evidence/e5_direct_local_certificate_2026-12-27.md`.
- E5 conditional ledger: `evidence/e5_cassels_tate_residual_ledger_2026-12-27.md`.
- Manifest: `evidence/SHA3_NOTE_MANIFEST.json`.

## Questions for an external referee

1. Is the local-image formula orientation (phi vs phihat) and the `T` Kummer class
   handled correctly at all primes, especially additive reduction at 3?
2. Is the direct `Q(zeta_3)` reconstruction of both Selmer groups an adequate independent
   check of the ratio computation? What exact local Tate-duality or precision proof
   would you require beyond the sampled-point certificate?
3. Are the ranks certified sufficiently for the rank-2 controls (7 full mwrank, 2 mwrank
   2-Selmer upper bound + PARI lower, 1 PARI ellrank lower=upper=2 due mwrank stall)?
4. Is the rank-2 excess-2 detection statement publishable as an out-of-family calibration,
   and should it be added to the note (currently excluded by spec decision 7)?
5. What exact saturated-basis/regulator certificate would be acceptable for E5's
   unconditional claim, given the 2-saturation and Arb work already present?
