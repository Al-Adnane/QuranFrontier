# Connecting the core Qurʾān math model: Specification & Verification Document

2026-12-25, version 2. **Status: approved by Adnane Addioui and built the same day. Outcome in §7.**

Version 1 of this document said there was no core Python model and proposed a new file. That was wrong. The core
was already built. This version adds no new model: it connects what exists.

## 1. What is already built (run on 2026-12-25)

| Part | File | Result |
|---|---|---|
| Core model: maps, propositions, ledger | `core/model.py`, defined in `MODEL.md` | 6,236 of 6,236 verses; 19 of 19 tests pass |
| The frameworks on one verse | `cqrf_cli analyse`, `core/analyse_all.py` | 112:3 and 103:1 run |
| Grammar into predicate formulas | `core/math_translation.py` | 6,172 verses get an expression; 41,837 of 74,724 grammar entries get a role |
| Meaning formulas, proved by two provers | `qmath/` | 17 verses: surahs 1, 109, 112 |
| Foundations, sound, al-Fātiḥa's layers | `ml/fatiha_master.py` | al-Fātiḥa |

## 2. The gap

No file in `core/`, and not the `analyse` command, calls the grammar translator, `qmath` or `fatiha_master`. So
the core answers for every verse but never shows a formula of its grammar or its meaning.

## 3. What will be done

1. `analyse` gains two sections for any verse: **grammar formula** (from `math_translation`) and **meaning formula**
   (from `qmath`, with proofs, sources and what is open). With no meaning formula it says `?`. It never guesses.
2. `analyse --math` prints symbols only. Arabic roots and English role names get symbols from one table.
3. One symbol table: the 16 relations inside `fatiha_master.py` join the table in `qmath`. "Begets" keeps its first
   symbol `ι`; the duplicate `φ` I added in surah 112 goes.
4. `qmath` can prove across all entered surahs together, and refuses sources that contradict each other.

No new model file, no rewrite of `core/model.py`, no file deleted.

## 4. Limits

- The grammar formula states grammatical function, not meaning (the module says so itself).
- 32,887 grammar entries have no role yet. They stay marked as unclassified.
- Meaning formulas are written from the commentaries, then proved: 17 verses have them, 6,219 do not.

## 5. Source conflicts

None: no new claim about the Qurʾān is added.

## 6. Success criteria

- [x] `analyse` answers for all 6,236 verses, with both new sections
- [x] `--math` output holds no Arabic and no English, for every verse
- [x] Al-Fātiḥa's formulas are unchanged; `φ` is gone and no two symbols share a meaning
- [x] Declared results for 1, 109 and 112 are reproduced by both provers
- [x] Every present test passes
- [x] Changed files are backed up first; nothing is committed

## 7. Outcome

- `analyse` answers for 6,236 of 6,236 verses with both new sections; `--math` holds no Arabic and no English for any.
- Al-Fātiḥa's `--math` and `--json` output is byte-identical to before, for Ḥafṣ and Warsh.
- 852 tests pass, 3 skipped, 0 failed (11 are new: `tests/test_connected_formulas.py`). Lean accepts 55 theorems.
- `cqrf_cli prove` proves over all entered surahs and refuses contradictory sources, naming the claims.

**One departure from §3.** The grammar formula is not taken from `math_translation.translate`, as planned, but from the
numbered word-by-word iʿrāb of the verse records, by the new `math_translation.structure`. Reason: `translate` gave
8,087 of 13,252 verb entries a noun's role, because the verb's clause also names its agent. That error is fixed in
`translate` too. With `structure`, 47 of 77,432 words have no term and show `?`; most are disconnected letters.

**Known gaps.** In 5 verses the root source counts words differently, so roots are left out there. 6,219 verses have no
meaning formula. Backup of every changed file: `_archive/mathfix_2026-12-25/before_connect/`. Nothing is committed.
