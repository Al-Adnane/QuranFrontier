# The model complete in Lean: Specification & Verification Document

2026-12-25. **Status: approved by Adnane Addioui and built the same day. Outcome in §7.** §2 describes the state before.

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

- [x] `lake build` from an empty cache passes and includes every theorem
- [x] Every row of the table in §2 has its Lean proof; the coverage gate passes
- [x] The gate is shown to fail when one proof is removed
- [x] The audit finds only Lean's standard axioms
- [x] Al-Fātiḥa's output is byte-identical; all present tests pass
- [x] Changed files are backed up first; nothing is committed

## 7. Outcome

One `lake build` from an empty folder passes with **792 theorems**: 85 on the mathematics (`research/math/formal`)
and 707 on the Qurʾān model (`research/cqrf/qmath/lean`: 102 proofs, 573 worlds, 32 on al-Baqarah). All rest on
Lean's standard axioms only.

A full test run on the final files gives 859 passed, 0 failed, 3 skipped. (The run before it had 3 failures, since fixed.) Al-Fātiḥa's `--math` and `--json` output is byte-identical (Ḥafṣ, Warsh).
Backup: `_archive/mathfix_2026-12-25/before_lean/`. Nothing is committed.

**How completeness is known.** Nothing is listed by hand. The model is built for all 20 readings while every
question it puts to Z3 is recorded: 3,196 answers. Each must follow from a Lean theorem. The gate
(`python -m research.cqrf.ml.certify --check`, `tests/test_lean_complete.py`) reports 0 gaps. In a scratch copy it
caught a removed proof, a weakened statement and a `sorry`.

**Added beyond §2 and §3**, because the model claims them too: where each commentator agrees with, differs from or is
silent on the protocol; that the listed proofs are the only minimal ones; the symmetries; all 20 readings, not 2; the
general theorem P10; and `cqrf_cli prove`, which now answers only after Lean confirms.

**Three false statements found in the model's own documents, and corrected** (`MODEL.md`, `THEOREM.md`, the theorem
ledger). None affected a result on the Qurʾān.

1. "Reversal is always in the kernel." False: `ab` and `ba` differ. Lean: `P10_reversal_not_always`.
2. "If all n-grams are distinct, the deck determines the word." False: `abaca` and `acaba`. Lean:
   `P10_distinct_not_enough`; the correct condition is `P10_when_starts_differ`.
3. The collision counts for n = 2 (96, 96, 0) are 3,632, 164 and 3,468.

The second one was also in an exported problem (`tools/export_math_problems.py`), corrected there too. `ALGORITHM.md`,
`PACKAGE_README.md` and `core/prover.py` still said that P1, P2, P6, P9 and P10 have no Lean proof; updated.

**Still not in Lean**, besides §4: that the BEST formula counts Eulerian paths (a cited theorem, checked on small
cases), and ν, the reduction of the written text to 28 letters (Python).

**Left as found.** The stored ledger grades T9 "measured"; `proof_ledger.py` says Lean proves it. *Corrected: Lean proves only half
of it, see `CLAIM_BOARD_SPEC.md` §2.* This is conflict `CONF-1`,
recorded on purpose and expected by a test, so it is not settled here. Running `tools/proof_ledger.py` would
overwrite that entry. `core/model.py` calls W_n a monoid on Σ^(n−1) ends; the ends hold up to n−1 letters. The wording
is stamped into the surah files, so it was not changed. `research/cqrf/build/` is an old packaged copy that
still has the false statements; it is not in git and nothing here uses it.
