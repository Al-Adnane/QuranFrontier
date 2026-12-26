# The model complete in Lean: Specification & Verification Document

2026-12-25. **Status: awaiting approval. Nothing in this document is built yet.** No new surah is added until it is done.

## 1. What "perfect on Lean" means here

Every logical or mathematical claim the model makes is checked by Lean 4 in one build, with no `sorry`, no axiom of our
own and no `native_decide`. If any claim lacks a Lean proof, the build check fails and names it.

## 2. What Lean checks today (audited 2026-12-25)

A clean build in an empty folder passes: 53 theorems in `research/math/formal`. A separate generated file,
`QuranKernel.lean`, adds 55 theorems on surahs 1, 109 and 112. The rest is not in Lean:

| Claim | Count | Checked by today |
|---|---|---|
| Results marked *open* (neither provable nor refutable) | 17 | Z3 only |
| Sources do not contradict themselves | 10 source sets, and the protocol | Z3 only |
| Al-Fātiḥa master model: proved or refuted, 3 commentators, 2 readings | 55 results, 93 proofs | Z3 only |
| Al-Fātiḥa master model: open | 23 | Z3 only |
| Protocol conclusions Q1 to Q7 | 7, by 8 proofs | Z3 only |
| Contradictions between commentators (such as 1.A11, 1.A12, 1.IK5) | 3 known | Z3 only |
| "No spare premise" in each proof | every proof | Z3 only |
| Propositions P2, P6, P9 of the core model | 3 | Python tests only |
| P3 and the CHSH bound | 2 | Z3 only |
| P8 (al-Baqarah, 286 verses) | 1 | Python only |

Also: `QuranKernel.lean` is outside the project's Lean build, so `lake build` passes without it. `MODEL.md` §11 still
says one proof uses `native_decide`; it no longer does.

## 3. What will be done

1. **Open and consistent, by small worlds.** To show a result is open, give Lean two small concrete worlds in which every
   premise holds: one where the result is true, one where it is false. One world shows that sources are consistent.
   Tested before writing this: all 45 worlds needed for the first two rows exist, with at most 4 beings, and Lean
   accepts all 45.
2. **No spare premise:** for each premise of each proof, a world where the others hold and the result fails.
3. **Al-Fātiḥa master model and protocol:** the same generator covers them, for both readings and all three commentators.
4. **Contradictions:** Lean proves `False` from exactly the named claims.
5. **Core propositions:** P2, P3, P6, P8, P9 and the CHSH bound written and proved in Lean.
6. **One build:** everything goes under `lake build`, and the existing axiom audit covers every theorem.
7. **A coverage gate:** a test compares the model's list of claims with Lean's list and fails on any gap. Adding a surah
   then requires its Lean proofs automatically.
8. `MODEL.md` §11 is corrected to match.

## 4. What Lean cannot certify

- That a formula is the right translation of a verse. Lean proves what follows from it, not that it is faithful.
- That a quotation is in its source. That stays a word-for-word check in Python, as does P7 (stored numbers equal their
  definitions), which is about files.
- The grammar formula: it records the iʿrāb and claims nothing to prove.

## 5. Outside this work

`core/nomos/formal/FrontierQu` (8 files) is a separate, older project. None of its files compiles here (it needs
Mathlib), it mentions `sorry` in 4 files, and it takes 6 statements as axioms, some about the readings and the
Sharīʿa. The Qurʾān model does not use it. It is left as it is, and nothing here relies on it.

## 6. Success criteria

- [ ] `lake build` from an empty cache passes and includes every theorem
- [ ] Every row of the table in §2 has its Lean proof; the coverage gate passes
- [ ] The gate is shown to fail when one proof is removed
- [ ] The audit finds only Lean's standard axioms
- [ ] Al-Fātiḥa's output is byte-identical; all present tests pass
- [ ] Changed files are backed up first; nothing is committed
