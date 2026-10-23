# Reconciliation: the "CQRF v1.1 authoritiative release" against this repository

2026-10-23. A document titled *CQRF v1.1 - Authoritative Production Release* was reviewed
against the code. It is **not a superset** of this repository. It is a smaller, different
system that would revert four corrections, and it adds three things worth taking.

## 1. What it would undo, with evidence

### 1.1 The dagger alif — the largest regression

The document pins `preserve_dagger_alif=False` as the default and its `strip_tashkeel`
deletes `U+0670`. Running its own algorithm and this repo's on 2:2:

| | letters | normalised form |
|---|---|---|
| the document | **26** | `ذلكالكتبلاريبفيههديللمتقين` |
| this repo | **28** | `ذالكالكتابلاريبفيههديللمتقين` |

It loses the alif in **ذَٰلِكَ** and in **ٱلْكِتَـٰبُ**, so the words come out as ذلك and الكتب
rather than ذالك and الكتاب. This is the v1.1 defect that this repository corrected to
**v1.2** after Ansari's ruling that the dagger alif is a real letter: **4,367 of 6,236
verses (70%) carry one, 9,726 in total.** The document's title claims v1.1 is authoritative;
v1.2 exists precisely because v1.1 was wrong.

### 1.2 `naskh_status: str = "Muhkam"`

A per-verse default of *Muḥkam*. This is the exact fabrication this repository removed, when
it stamped 1,144 citations with a status no source had said. The live schema has the field
and requires one of `Muḥkam | Mutashābih | Nāsikh | Mansūkh | Unassessed`, with
**`Unassessed` as the honest empty state**. A default is a claim per verse.

Related, and also already settled here: a naskh *boolean* is a category error, because the
counts differ by school (Ibn al-Jawzī ≈ 20, Shāh Walīullāh ≈ 5). The corpus holds 94 cited
determinations instead of flags.

### 1.3 `revelation_type: str = "Medinan"`

Same defect: a default place-of-revelation. This repository removed it after it mislabelled
al-Fātiḥa. `revelation_type` is now read from the corpus per verse, not defaulted.

### 1.4 Weaker guardrails

| | the document | this repository |
|---|---|---|
| forbidden keys | ~25 | **81** |
| equality claims | 0 | **5** |
| regex patterns | 1 | **14** |
| evasion handling | exact lowercase match | `canonical_key` (camelCase → snake), `-`/space folding, **and** a compact form with underscores removed |

The document's single regex `(barakah|hidayah|iman|taqwa|divine).*\d` would not catch
`barakahScore`, `BARAKAH_SCORE`, `hidāyahIndex` with a diacritic, or the compact
`barakahscore`. This repo's `guardrails.canonical_key` handles those, and
`FORBIDDEN_EQUALITY_CLAIMS` separately blocks claims that a Level-4 metric *equals* meaning.

## 2. What it lacks entirely

It is a schema and package skeleton. It contains no corpus:

- no tafsīr works (this repo: **17 works, 81,050 verse-spans**)
- no word-level sciences (77,432 words of rasm, meanings, ṣarf; 6,236 of iʿrāb, tajwīd,
  qirāʾāt)
- no classical corpus families (1,075 records: naskh 94, wujūh 475, amthāl 16, qiṣaṣ 490)
- no agentic layer, no epistemic rules, no refusal machinery
- no tests beyond three placeholder files

It also does not compile as pasted: the document **restarts twice** and truncates
mid-expression at `"level3_rhetoricalFramework": self`. It is an assembled artifact, not a
release.

## 3. What it adds, and has been adopted

### 3.1 The Qur'anic basis for the hierarchy — taken

The document cites three verses that justify treating a computational layer as auxiliary.
They were **absent** from `MODEL.md`; they are now in it:

- **18:109** — the ocean as ink runs out before the words of God
- **6:59** — the keys of the unseen belong to Him
- **17:88** — mankind and jinn cannot produce its like

The reasoning was already in the code (Level 4 narrowed, forbidden keys enforced); the
textual justification was missing. That is a real improvement and it came from this review.

### 3.2 A packaging gap it correctly identifies

| layer | status here |
|---|---|
| `api/` (REST, GraphQL) | **absent** — entry points are `python3 -m research.cqrf.tools.*` |
| `cli/` | **absent** as a package; 25 `python -m` tools instead |
| `indexer.py` | absent as a module; indexing is distributed across `surface`, `tafsir_direct`, `tafsir_app` |
| JSON-LD `@id`/`@type` export | absent; the corpus is a plain JSON document |

These are genuine gaps for anyone wanting to consume the model as a service rather than as a
repository. Building them is a real task, not a correction.

### 3.3 `ABJAD_MASHRIQI` with hamza variants pre-mapped — not adopted

The document's table maps `أ`, `إ`, `آ`, `ء` all to 1 and `ى`/`ئ`/`ة` to their base letters.
That duplicates work `normalize_sigma28` already does, and makes the table fail its own
invariant: this repo's `abjad.py` asserts at import that the table's keys are **exactly**
Σ₂₈ and its values are exactly the al-Ḥisāb al-Jumalī sequence. A table with 34 keys cannot
satisfy that assertion, and the assertion is what stops a variant letter being silently
counted twice.

## 4. Verdict

Adopt: the Qur'anic basis (done), and seriously consider the API/CLI packaging.
Reject: the normalizer, the two defaults, and the guardrail set. Those four are regressions
against corrections this repository made on evidence, and the normalizer one alone would
mis-count 70% of the Qur'ān.

The document's own framing — hierarchy, permitted uses, forbidden claims — is sound, and this
repository already implements it more strictly. What it is not is *authoritative*: v1.1 is
the version this project superseded.
