# Preregistration: independent Stage-1 3-isogeny descent (2026-12-27)
Written before the engine (scripts/indep3.py) existed or was run. Authority: owner approval in chat, spec `specs/SHA3_INDEPENDENT_3DESCENT_SPEC_2026-12-27.md`. BSD stays OPEN; this is a second implementation by the same author, not an outside confirmation.
Input sets (work/set_A.tsv, set_B.tsv, set_D.tsv) and expected Stage-1 dimensions dim Sel^phihat(E') are fixed here, with sha256 in HASHES.txt:
- A: the 17 rank-2 controls, expected = stored direct dimension (4 on 13 curves, 1 on 4).
- B: 300 family curves, seed 20261227, converted to Tate form by scripts/tate.py (Fractions, no PARI), expected = stored family direct dimension.
- D: published values (van Beek-Fisher Example 4.2; Cohen-Pazuki Lemma 7.1 for E_kp, k in {1,2,4}, primes 5..199).
Criteria I1-I6 are those of the spec, section 6. A disagreement stops the run and is reported as a conflict. UNDECIDED local tests are counted and never guessed. Set C (random Cremona curves) is deferred until A, B, D are done.
Method limits fixed now: exhaustive local enumeration only for p <= 500 (tree), smooth-point search with polynomial root finding for any p; numpy allowed; no PARI, Sage, sympy or project script imported by the engine.

## Stage 2 and set C (added 2026-12-27, before stage2.py was run on any set)
Authority: owner approval in chat ("yes, run Stage 2 now and set C"); criteria J1-J7 are in the spec addendum. Stage-2 input sets and expected dim Sel^phi are fixed in work/set2_D.tsv (published and lemma values), set2_A, set2_B, set2_F (stored first-implementation values); their hashes are in HASHES2.txt. Stage 1 engine (indep3.py) is frozen at the hashes in work/ENGINE_FINAL_HASHES.txt and is not changed for Stage 2. Set C inputs are produced by setC/make_setC.gp (seed 20261229); expected values for set C come from the first implementation and are fixed (hashed) before the new engines run on it.
