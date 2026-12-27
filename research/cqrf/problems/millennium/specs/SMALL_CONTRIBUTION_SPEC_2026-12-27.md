# Spec: smallest honest contribution from the BSD track (DRAFT, awaiting owner approval)

Date: 2026-12-27. Status: specification only. Nothing run or committed. BSD remains OPEN.

## 1. What the files show (inventory, 2026-12-27)

| Item | On file | Already on record elsewhere? | Value as a contribution |
|---|---|---|---|
| Analytic rank 3, E1–E4 (certified L'''(1)) | G4 + H1 receipts, reviews | Yes: LMFDB calls r_an <= 3 rigorous for N <= 500000 (modular symbols) | Independent second method only |
| MW bases and regulators, E1–E4 (M1) | candidate certificate | Yes: Cremona/mwrank generators, same lattice (ratio 1 to 40 digits) | Reproducibility only |
| BSD quotient = 1 (rank 3) | `sha_normalization_2026-12-27.md` | Yes: LMFDB analytic Sha 1 (rounded) | None (conditional, numerical) |
| Sha(1862a1)[3] = 0 by 3-isogeny descent | `sha3_e5_selmer.py`, `sha3_e5_selmer_review.py`, notes | Not found (LMFDB curve page, limited web/arXiv search) | **Candidate** |
| 201042o1, 308691b1 (rank 3, torsion Z/3, true quotients) | `second_batch_candidates.json`, `certify_n201042.py`, `certify_n308691.py` | Rank and generators tabulated; Sha[3] not found stated as proved | **Candidate, if descent is run** |
| p-adic at p = 5 | diagnostic | n/a | Blocked |
| Sha[3] for E1–E4 | none | n/a | Blocked (no 3-isogeny; needs 3-descent software) |

Conclusion: the only items that may not be on record are odd-primary Sha statements proved by 3-isogeny descent. Everything else is reproduction.

## 2. Proposed deliverable

A short data note:

"Sha[3] = 0 for three elliptic curves over Q of rank 2 and 3 with a rational 3-isogeny (1862a1, 201042o1, 308691b1), by explicit phi/phi-hat descent."

For each curve: the isogeny and dual, local Kummer images at every bad prime and at 3, the two isogeny Selmer groups, dim Sel_3, rank, and the conclusion Sha[3] = 0. Combined with Sha[2] = 0 from PARI's 2-descent where it applies, the note can state Sha[6] = 0 where both hold. It states plainly that BSD, Sha finiteness and #Sha = 1 are not proved.

The rank-3 cases (201042o1, 308691b1) are what make it worth more than the rank-2 pilot.

## 3. What must be done (in order)

1. **Close a gap in the E5 local images.** The review found the local classes by random sampling. Sampling shows classes are in the image; it does not show the image is no larger. Each local image size must be fixed by the standard formula (size of alpha(E(Q_p)) in terms of #E[phi](Q_p), the Tamagawa ratio c_p(E')/c_p(E), and |phi'(0)|_p at p = 3). Then sampling only has to hit that many classes. The Selmer-ratio check already on file is consistent with this, but each local size needs its own line of proof in the note.
2. **External review of E5 (M4).** Someone outside this pipeline checks the local images at 2, 3, 7, 19, the orientation of the Selmer ratio, and the exact sequence.
3. **Run the same descent on 201042o1 and 308691b1.** Generalise `sha3_e5_selmer.py` (it is hardcoded to E5: primes 2, 3, 7, 19). Bad primes: 2, 3, 17, 73 and 3, 37, 103. Quotients and isogeny maps are already in `second_batch_candidates.json`. Precommit parameters; capture logs with real exit codes.
4. **Novelty check on the method and the curves.** The method itself is known (3-isogeny descent; I believe Cohen and Pazuki published an elementary version, Acta Arithmetica 2009, but I have not verified the reference). Check whether Magma-based tables or papers already list Sha[3] for these curves. Ask one specialist if possible.
5. **Write the note** (about 4 pages) with a JSON certificate and reproduce commands per curve. No Quran-stack material in it (GOVERNANCE.md).

## 4. Success criteria

- For each of the three curves: dim Sel^phi + dim Sel^phihat gives dim Sel_3 = rank + 1 (torsion Z/3), so Sha[3] = 0.
- Every local image size has a written justification, not only a sample count.
- An external reviewer accepts at least E5; the two rank-3 curves pass the same checks.
- The novelty check finds no prior record, or the note is relabelled as an independent verification.

## 5. Risks, stated plainly

- Specialists may regard this as routine: the method is standard and Magma can run it. The note's value is the explicit, checkable record for these curves, not new mathematics.
- If a rank-3 curve gives dim Sel_3 > rank + 1, Sha[3] could be nonzero (or the computation wrong). Under the analytic Sha of 1 this is not expected, but it would be the more interesting outcome and must be reported, not hidden.
- None of this advances BSD itself.

## 6. Checklist for approval

- [ ] Owner approves this spec.
- [ ] Step 1 (local image sizes) written for E5.
- [ ] Step 3 run for 201042o1 and 308691b1, logs captured.
- [ ] Step 2 external review requested (owner chooses the reviewer).
- [ ] Step 4 novelty check done.
- [ ] Note drafted; BSD OPEN in every line.
