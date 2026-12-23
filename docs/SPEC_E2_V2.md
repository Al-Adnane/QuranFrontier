# Specification & Verification Document — E(2) v2: the layered mathematical object

**Status:** DRAFT — awaiting Adnane's approval. Nothing in this document is built.
**Date:** 2026-12-23 · **Branch:** `cqrf/sixteen-layers`
**Extends:** `docs/SPEC_BAQARAH_MATH_EXPLANATION.md` (E(2) v1, approved and built as schema `E-1.0`).
v1 stays untouched; v2 is a new schema (`E-2.0`) in the same artifact.
**Scope:** Sūrat al-Baqarah only (2:1–2:286), as the reference instance.

---

## 1. The deliverable, in one sentence

E(2) v2 keeps everything v1 proved and adds, in one object, the four layer-systems kept in
parallel (20 knowledge layers, 57 sciences / 10 groups, 20 riwāyāt, the two classical
discipline lists), plus the theorem layer (T1–T9), the quantum metrics, the deck-kernel
measures, and the agentic rules R1–R4 — every addition source-or-abstain, every conflict
carried visibly, nothing averaged, nothing invented.

Systems added to v1's `(V, W, S, X, Π, M)`:

| System | What it is | Where it lives |
|---|---|---|
| **L** — knowledge layers | 16 measured CQRF layers + 4 added = **20 per-verse layer entries** | `V[v].payload.layers` |
| **G** — groups | the 10 named groups of the taxonomy, over **57 sciences** | `S[s].payload.group` |
| **R** — riwāyāt | **20 readings per verse**, live store and record snapshot side by side | `V[v].payload.riwayat` |
| **F** — classical lists | al-Suyūṭī al-Itqān **80/80** + al-Zarkashī al-Burhān **47/47** | top-level `F` |
| **T** — theorems | T1–T9 with grades, Lean/z3 provenance, the T9 conflict | top-level `T` |
| **Q** — quantum metrics | per-verse density-matrix profile (285/286 defined) | `V[v].payload.quantum` |
| **D** — deck kernel | deck-kernel size per word (exact) and per verse (bit length) | `W[w].payload.deck`, `V[v].payload.deck` |
| **A** — agentic rules | R1–R4 as code, canary self-tests, domain audits, receipt | top-level `A` |
| **CONF** — conflicts | every conflict carried, both sides byte-stored, none resolved | top-level `CONF` |

Note on the number 20: it appears twice by design — 20 knowledge layers (16 measured + 4
added) and 20 riwāyāt per verse. Both are present; they are different axes and are never
mixed.

## 2. What is measured today (figures with sources)

All figures measured 2026-12-23 on this machine. Store: `~/.cache/tafsir-mcp/quran.db`
(read-only, ~234 MB) via `QURAN_TAFSIRCENTER_DB`; `data/external/` copy absent.

**Existing object (v1 baseline, `BAQARAH_MATH_EXPLANATION.json`):**

| Quantity | Value | Source |
|---|---|---|
| Verses / words / sciences | 286 / 6,117 / 57 | artifact; `word_content_rasm` surah 2; `discipline_map.TAXONOMY` (list, n=57) |
| Claims | 14,627 = FACTUAL 286 + ATTRIBUTED 14,302 + ABSTAIN 39 | artifact `X` |
| Size / buildHash | 13.18 MB / `5c6a571c…` (`Pi`) | artifact |
| Rebuild / tests | 2.3 s / 22 of 22 green (~12 s) | `python3 research/cqrf/ml/baqarah_model.py`; `pytest research/cqrf/tests/test_baqarah_model.py` |

**System L (knowledge layers):**

| Quantity | Value | Source |
|---|---|---|
| Measured corpus layers | 16 / 16, ≈ 11.8 s | `discipline_map.measured_state()` |
| Corpus evidence counts | tafsir 81,050 · asbab 201 · naskh 183 · wujuh 475 · amthal 16 · qisas 490 · fawasil 241 · iʿrāb 6,236 · gharib/lexemes 77,432 · qirāʾāt 6,236 · tawjīḥ 1,426 · tajwīd 6,236 · munāṣabāt 6,236 · aḥkām 6,232 · mutashābih 502 · uṣūlī 2,709 | same, `evidence` dict |
| Per-verse record coverage | tafsīr 286 · asbāb 89 · naskh block 286 (status *discussed* 35 / *not_discussed* 251) · fawāṣil 286 · iʿrāb 286 · gharib 285 · qirāʾāt 286 (20 each) · tawjīḥ 286 (*present* 95 / *variants_without_tawjīḥ* 180 / *no_variant* 11) · aḥkām block 286 (content predicate, §4) · mutashābih block 286 (content predicate, §4) · uṣūlī 193 · waqf positions 57 · waqf marks 210 · morphological roots 285 · hermeneutic register 286 · rhetoricalFramework 0 · dalālah claims 0 · speechAct 0 | `surah_002_1_286_cqrf.json` |
| Tajwīd store rows | 286 | `ayah_content_tajweed` surah 2 |
| Balāgha devices | 54 / 286, ≈ 38.5 s; each tag carries work + source + locator (e.g. 2:2 al-Bayḍāwī, *Anwār al-Tanzīl*) | `core/balagha.py: tag()` |

**System G (groups):** `LAYERS` = 10 groups; the 57 disciplines distribute
{1:6, 2:6, 3:4, 4:5, 5:8, 6:10, 7:8, 8:3, 9:3, 10:4} = 57 (`discipline_map.py`).

**System R (riwāyāt):** 20 per verse × 286 = 5,720 status cells in 0.26 s —
**agrees 2,384 · differs 3,303 · unverified 33** (live `record_layers.riwayat()`).
Record snapshot (`level1.qiraatSummary` / `canonicalReadings`) disagrees with the live
store at **2:132 and 2:219** (15 differs / 5 agrees vs 14 / 6; the Hishām cell) — see §3.2.

**System F (classical lists):** `frameworks.catalogue()` in 0.001 s —
Itqān 80/80 indexed (held 15 · cited 23 · absent 22 · partial 11 · not_indexable 5 ·
computed 4); Burhān 47/47 with volume/page; both works fully found (0 missing).

**System T (theorems):** `theorem_ledger.json` (`generatedAt` 2026-10-11T23:47:35Z) —
T1–T9: hand_proof 4 (T1, T2, T4, T7) · machine_bounded 2 (T3, T5) · machine_complete 2
(T6, T8) · measured 1 (T9); percentMachineChecked 44.4; notChecked 3; toolchains
{lean: true, z3: true}. Nine `.lean` files under `research/math/formal/`; `sorry` occurs
only inside comment headers that state its absence. T9's grade conflicts with its source —
see §3.1.

**System Q (quantum):** `quantum_profile()` — 285/286 defined; 2:1 undefined
(`reason: "too short"`, n=3). Record `level4.quantumProfile` == core module output for
**0 / 286 mismatches** (0.1 s). Keys include `chsh` (classicalBound 2.0,
violatesClassicalBound), `vonNeumannEntropy`, `purity`, `spectralGap`, and the
`noPhysicalClaim` note.

**System D (deck kernel), canonical extraction `normalize_sigma28`:**

| Quantity | Value | Source |
|---|---|---|
| Word deck sizes, n=6,117 | 1.1 s · kernel=1: **5,893** · >1: **224** · max size **8** | `deck_kernel_size(normalize_sigma28(word), 2)` |
| Verse deck sizes, n=286 | 5.5 s · kernel=1: **1** (2:1) · >1: 285 · max **417 decimal digits (1,384 bits)** at 2:282 | same over verse letter sequence |
| Extraction parity | 0 mismatches vs record `letterCount_sigma28` | `core/normalizer.py: count_letters_sigma28` |

**System A (agentic):** `agent/epistemic.py` (209 lines) — R1 `weigh()`, R2
`Evidence.check_use()`, R3 `Synthesis.check()`, R4 `Evidence.check_dalalah()`; violations
raise `Violation` instead of being prose-softened; `Synthesis.receipt()` emits
`rulesApplied` + sha256 digest. `AGENTIC_LAYER.md`: 17 tests, corpus of 49,870 spans (as
stated there).

**Audit facts that shape the design:**

| Fact | Value | Source |
|---|---|---|
| dalālah labels per verse | **0 / 286**, with a methodological note refusing per-verse qatʿī/ẓannī labels | record `level3.dalalahClaims` |
| ATTRIBUTED claims with 2+ sources | **0** (max evidence length 1; missing locator 0) | artifact `X` |
| naskh, two instruments | family count **183** (`classical_corpus` familyCounts) vs audit records **94** (confirmed 26 · number_only 57 · contradicted 11; Ibn Ḥazm 91 · Ibn ʿAbbās 2 · Ibn ʿUmar 1) | `measured_state` / `naskh_audit.audit()` — never summed |
| Toolchain | sympy 1.14.0 (installed ad hoc, not in requirements.txt); z3 CLI at `/opt/homebrew/bin/z3`, python z3 module absent; joblib absent → 2 pre-existing collection errors (`test_fatiha_theory`, `test_quran_math_translator`) | environment, this session |

## 3. Known conflicts and constraints (must not be silently resolved)

1. **T9 grade conflict (carried; decision §8.1).** `theorem_ledger.json` says T9 =
   `measured`. `tools/proof_ledger.py` (`THEOREM_CLAIMS`) says `machine_complete`, citing
   `GapLaw.lean: dense_prefix_all`. `GapLaw.lean`'s header reads "T9 (was MEASURED, verified
   ℓ ∈ [2,60] by bitset DP)" and then gives a proof by excess reformulation. The ledger was
   generated 2026-10-11; the source evolved after. E(2) v2 stores **both grades** in the T9
   node and a `CONF` entry; it does not pick one.
2. **Riwāyāt snapshot vs live (carried; decision §8.2).** At 2:132 and 2:219 the record's
   `qiraatSummary`/`canonicalReadings` (15 differs / 5 agrees) disagree with live
   `record_layers.riwayat()` (14 / 6); the differing cell is Hishām. Both sides are stored
   per verse (`statusLive`, `statusAsRecorded`) and both verses get `CONF` entries. No
   averaging, no silent preference.
3. **Stale "51 sciences" labels (fix pending §8.3).** `baqarah_model.py` lines 12, 678, 943
   hardcode "51 sciences" (docstring, comment, `meta.generatedFrom.taxonomy`) while
   `TAXONOMY` and `scienceCount` are 57 — the current build is internally inconsistent.
   The fix is label-only and makes the string dynamic; no test pins the literal (the test
   asserts `scienceCount == len(TAXONOMY)`).
4. **Concurrent process.** `discipline_map.py` carries uncommitted edits by another process
   (TAXONOMY 51 → 57, +89 lines); the artifact was regenerated by it at 03:03 today. v2's
   build depends on the current tree, so `Π` records sha256 of every key input
   (`discipline_map.py`, the record, `theorem_ledger.json`, `epistemic.py`, `frameworks.py`,
   `normalizer.py`). Commits remain by explicit path only, never `git add -A`.
5. **ABSTAIN register 39 vs bucket predicate 41 (documented, not a bug).** The register
   counts measured buckets; the predicate's two extra rows are Aḥruf Sabʿah (measured
   covered, 286/286 qirāʾāt rows) and Muḥkam/Mutashābih (measured partial, 37/286). The
   difference is stated in the verify doc, not reconciled away.
6. **dalālah 0/286 is a refusal, not a gap.** The corpus refuses per-verse dalālah labels
   exactly as R4 demands. v2 records this as enforcement evidence (`A.domainAudits`), never
   as missing data to be filled.
7. **No adjudicable pairs over X.** Every ATTRIBUTED claim is single-sourced (0
   multi-source), so R1-style adjudication over the claim set would be vacuous. The agentic
   layer therefore instantiates via **canary self-tests** (§4-A) plus honest
   `notInstantiated` entries — it does not invent two sides to adjudicate.
8. **Carry-forward from v1, still binding:** per-school records parallel, never averaged;
   no generated tafsīr, fatwā, or spiritual scores (`core/guardrails.py`);
   "100%" = honesty invariant; store path via `store_paths.py` (env
   `QURAN_TAFSIRCENTER_DB`); no file deletions; conflicts shown, never resolved silently.
9. **Candidate classical sources (user-provided; fetched and inventoried this session,
   2026-12-23).** These are the pool for the classical discipline-lists track (F's
   companion alignment). Inventory is factual — what each page actually returned:

   | # | Source | What it is | Status |
   |---|---|---|---|
   | 1 | `shamela.ws/category/4` | Al-Shāmila catalogue: "كتب علوم القرآن وأصول التفسير", **312 books** (all entries fetched: 312 unique book links) | usable — enumeration of candidate classical works |
   | 2 | `alukah.net/library/0/146036/` | Al-Alukah library collection page ("المكتبة القرآنية: علوم القرآن والتفسير — الجزء الأول، 600 كتاب") | usable as locator (collection index) |
   | 3 | `islamweb.net/ar/fatwa/14653/…` | Intended: fatwa on the difference between uṣūl al-tafsīr and ʿulūm al-Qurʾān | **CONFLICT — content mismatch**: fetched page served unrelated fatwa content (sins/repentance), not the titled text. Not cited; re-fetch needed |
   | 4 | `scribd.com/document/682931171/…` | Intended: "المدخل إلى علوم القرآن والتفسير — الشيخ أحمد السيد" | **ABSTAIN**: paywalled/login-gated, no document text retrieved |
   | 5 | `drive.uqu.edu.sa/_/dsjarbou/files/درس تعريف علوم القرآن.pdf` | Intended: UQU lecture PDF "درس تعريف علوم القرآن" | **ABSTAIN — 404**: dead link (raw and URL-encoded both 404) |
   | 6 | `books.almaaref.org/section.php?id=115` | Al-Maʿārif Islamic library section index | usable as locator only (section page, no single text) |
   | 7 | `archive.org/details/ahmedmadi81_…/021_Islamway_books_Ullum_AL_Quran_549` | Scanned book: ʿulūm al-Qurʾān (Aḥmad Māḍī, Islamway collection) | usable — citable single-work copy |

   The two dead/gated sources (#3, #5) and the paywalled one (#4) are recorded as
   ABSTAIN with reasons, never guessed around. The islamweb mismatch (#3) is reported as
   a conflict, not silently resolved. Nothing from these pages enters a claim without a
   locator.

## 4. The object, defined

Schema **`E-2.0`**. Top-level keys:
`objectType, schemaVersion, surah, verseCount, wordCount, scienceCount, claimCount,
claimTypes, meta, V, W, S, F, T, A, CONF, X, ABSTAIN_REGISTER, M, Pi`.

**V — 286 verse nodes.** v1 payload plus:

- `payload.layers` (**L**): exactly 20 entries, ordered, each
  `{layer, status, count?, predicate, source}` with `status ∈ {present, absent, ABSTAIN}`.
  The 16 measured layers with their per-verse predicates:

  | # | Layer | Per-verse predicate (source) | Coverage |
  |---|---|---|---|
  | 1 | tafsīr | `len(level2.classicalTafsir) > 0` | 286 |
  | 2 | asbāb al-nuzūl | `len(level2.asbabCitations) > 0` | 89 |
  | 3 | naskh | `layers.naskhLiterature.status == "discussed_in_naskh_literature"` | 35 |
  | 4 | wujuh wa-nāẓair | no per-verse index held → `ABSTAIN` (corpus 475 only) | 0 |
  | 5 | amthal | no per-verse index held → `ABSTAIN` (corpus 16) | 0 |
  | 6 | qiṣaṣ | no per-verse index held → `ABSTAIN` (corpus 490) | 0 |
  | 7 | fawāṣil | `layers.fawasil` word+letter present (computed from the Uthmānic text) | 286 |
  | 8 | iʿrāb | `len(wordSciences.irab) > 0` | 286 |
  | 9 | gharib / lexemes | any non-null in `layers.lexiconHeadwords` (4 works) | 285 |
  | 10 | qirāʾāt | `len(level1.canonicalReadings) == 20` | 286 |
  | 11 | tawjīḥ al-qirāʾāt | `layers.tawjih.status == "tawjih_present"` (all three status values stored) | 95 |
  | 12 | tajwīd | row in `ayah_content_tajweed` for the verse | 286 |
  | 13 | munāṣabāt | no per-verse index held → `ABSTAIN` (corpus 6,236, al-Biqaʿī) | 0 |
  | 14 | aḥkām | any non-null value in `layers.ahkamWorks` (content predicate) | build-measured |
  | 15 | mutashābih | non-empty `pairs` or `repeatedIn` in `layers.mutashabihLafzi` (content predicate) | build-measured |
  | 16 | uṣūlī form signals | `len(layers.usulFormSignals) > 0` | 193 |

  The four added layers:

  | # | Layer | Predicate (source) | Coverage |
  |---|---|---|---|
  | 17 | waqf pauses | `len(layers.waqfPositions) > 0` (parity with `waqf.pauses` checked at build) | 57 |
  | 18 | waqf marks | `len(layers.waqfMarks) > 0` | 210 |
  | 19 | balāgha devices | `balagha.tag(surah, ayah).count > 0` (tags carry work + locator) | 54 |
  | 20 | lexicon roots | `len(level4.morphologicalRoots) > 0`; `layers.lexicon_entries` cross-check per root, `ABSTAIN` reason where unresolvable | 285 |

  Layers 9 and 20 are deliberately distinct: 9 is headword-level (record, 4 works), 20 is
  root-level. The corpus-wide `gharib/lexemes` count (77,432) stays the corpus evidence for
  layer 9; it is never presented as a per-verse count.
  The 16 corpus evidence counts from `measured_state()` are stored once in
  `meta.layers.measuredEvidence` (instrument: read-only store queries, ≈ 11.8 s).

- `payload.riwayat` (**R**): an **ordered array of exactly 20 objects**
  `{reader, transmission, statusLive, statusAsRecorded, conflict}` — an array, never a
  dict, because the store's keys are `(reader, transmission)` tuples and JSON cannot carry
  tuple keys (observed failure this session). `conflict: true` at 2:132 and 2:219. Totals
  over the 5,720 live cells must equal agrees 2,384 / differs 3,303 / unverified 33.

- `payload.quantum` (**Q**): `quantum_profile(level1.textUthmani)` verbatim; build asserts
  equality with `level4.quantumProfile` (0/286 mismatches measured). 2:1 stores
  `{defined: false, reason: "too short", n: 3}` — an ABSTAIN, not a zero.

- `payload.deck` (**D**): `{bits}` only — the exact size reaches 417 decimal digits; it is
  reproducible via `deck_kernel_size(normalize_sigma28(text), 2)` and is not re-stored as a
  decimal string. Input is the canonical `normalize_sigma28` sequence (never a homebrew
  letter filter), with parity asserted against `letterCount_sigma28`.

**W — 6,117 word nodes.** v1 payload plus `text` (from `word_content_rasm`, joined on
`(surahNo, ayahNo, wordNo)`) and `payload.deck = {size, bits}` — exact size stored (observed
max 8).

**S — 57 science nodes.** v1 measured status plus `payload.group = LAYERS[str(layer)]`
(the 10 groups). Group distribution asserted {1:6, 2:6, 3:4, 4:5, 5:8, 6:10, 7:8, 8:3,
9:3, 10:4}. No crosswalk between disciplines and the classical lists is invented.

**F — 127 framework nodes** (`frameworks.catalogue()`): 80 `itqan:*` nodes
(`titleAr, heading, volume, page, status, by`) + 47 `burhan:*` nodes
(`titleAr, heading, volume, page`). Work metadata (author, edition, counts) and status
totals go to `meta.frameworks`. Provenance: `core/frameworks.py` + `FRAMEWORKS.md`.

**T — 9 theorem nodes**, each `{id, claim, gradeLedger, gradeSource, evidence, toolchain,
conflict}`. `gradeLedger` is what `theorem_ledger.json` holds; `gradeSource` is what
`tools/proof_ledger.py` declares; they differ only at T9 (`conflict: "CONF-1"`). Nine
`ATTRIBUTED` claims in `X` point at both files with locators. The ledger's own
`generatedAt` and sha256 are recorded in `Π.inputs`.

**A — agentic block:**

- `rules`: R1–R4, statements quoted verbatim from `agent/epistemic.py` with enforcement
  points (`weigh()`, `Evidence.check_use()`, `Synthesis.check()`, `Evidence.check_dalalah()`)
  and line locators.
- `canarySelfTests`: for each rule, the build constructs one deliberately violating
  `Evidence`/`Position` (e.g. a `daif` narration offered as `ḥujjah`; a dalālah label without
  a school; a position without holder+source; a ẓannī claim colliding with a qatʿī one) and
  records `{rule, raised: true, message, messageSha256}` from the caught `Violation`. This
  proves each rule fires inside this build, without attaching any scholarly content to the
  Qur'an — the canaries are about our own code, and say so.
- `domainAudits`: R4 → measured 0/286 dalālah labels + the corpus note (`enforced by
  corpus design`); R1 → `notInstantiated` (claims carry no thubūt labels; labeling them
  would invent semantics → ABSTAIN); R2 → `notInstantiated` (E(2) holds no graded
  narrations); R3 → `notInstantiated` (no synthesized positions in E(2); naskh bySchool
  holds determinations, not a synthesis).
- `receipt`: `{rulesApplied: [...], digest}` — sha256 over the canonical block, stable
  across rebuilds.

**CONF — conflicts register**, entries `{id, subject, sideA{source, value},
sideB{source, value}, status: "carried_unresolved", note}`:
`CONF-1` T9 grade · `CONF-2` riwāyat 2:132 · `CONF-3` riwāyat 2:219 · `CONF-4` the
Millennium-layer RH conflict (pointer into `M`, carried from v1, `statusAsGiven` vs ledger
both kept). Nothing in `CONF` is ever resolved by the build.

**X — claims.** v1 constructors unchanged: `FACTUAL | ATTRIBUTED(store, locator) |
ABSTAIN(reason)`. New claim families, all in the same 7-key shape: layer-coverage
aggregates (one FACTUAL per layer with its predicate and count), deck aggregates (word
kernel distribution; the single kernel=1 verse), quantum aggregates (defined count;
`violatesClassicalBound` count; both build-measured), riwāyat aggregate (the three cell
totals), T1–T9 (ATTRIBUTED, dual locators), A canary results (FACTUAL, one per rule).
Per-verse metrics live in payloads, not in X — X stays the claim ledger, not a data dump.

**Π — provenance.** `buildHash` (deterministic, sorted keys) + `inputs` (sha256 of
`discipline_map.py`, the record, `theorem_ledger.json`, `epistemic.py`, `frameworks.py`,
`normalizer.py`) + `toolchain` (python, sympy, store path) + `deterministic: true`. Input
hashes make the object self-describing under the concurrent tree (§3.4).

**meta.** `generatedFrom.taxonomy` becomes `f"TAXONOMY ({len(TAXONOMY)} sciences)"`;
`layers.systems` lists the four systems and their sizes; `guardrails` unchanged.

## 5. Success criteria (checkable)

1. **Node counts:** V 286 · W 6,117 · S 57 · F 127 (80+47) · T 9; all 10 groups present
   in S with the exact distribution of §4.
2. **L complete:** every verse carries exactly 20 layer entries; each is `present`,
   `absent`, or `ABSTAIN(reason)` — no cell missing; pinned coverages hold (286/89/35/0/0/
   0/286/286/285/286/95/286/0/…/193, then 57/210/54/285); build-measured content predicates
   (aḥkām, mutashābih) recorded in the verify doc.
3. **R complete:** 20 entries × 286 verses; live totals = 2,384 / 3,303 / 33 (5,720
   cells); 2:132 and 2:219 carry `conflict: true` with both sides stored; zero averaging.
4. **Q:** 285 defined + 2:1 ABSTAIN(`too short`, n=3); record/core parity 0/286;
   `chsh.classicalBound == 2.0` and `noPhysicalClaim` present on every defined profile.
5. **D:** word sizes kernel=1: 5,893 · >1: 224 · max 8; verse kernel=1 only at 2:1;
   `normalize_sigma28` parity vs `letterCount_sigma28` = 0 mismatches; verse payloads carry
   `bits` only (max 1,384).
6. **F:** 80 + 47 nodes with status totals held 15 / cited 23 / absent 22 / partial 11 /
   not_indexable 5 / computed 4; 0 missing.
7. **T:** 9 nodes; grades byte-match the ledger; T9 shows both grades and `CONF-1`;
   `Π.inputs` carries the ledger's sha256.
8. **A:** R1–R4 statements byte-match `epistemic.py`; 4 canary self-tests each record
   `raised: true` with a non-empty message; R4 audit = 0/286 + note; R1–R3
   `notInstantiated` with reasons; receipt digest identical across two builds.
9. **X audit:** only the three constructors; locator completeness 100%; forbidden-keys
   test green; ABSTAIN register = v1's 39 + one entry per L-layer ABSTAIN, all with reasons.
10. **CONF:** ≥ 4 entries, each with both sides byte-stored, all
    `carried_unresolved`; nothing in `M` altered.
11. **Determinism:** two consecutive builds → identical `Pi.buildHash`; full
    `test_baqarah_model.py` green (22 v1 tests kept + new ones; exact totals in the verify
    doc); `assert_epistemologically_safe` passes on every emitted record.
12. **Consistency:** `meta.generatedFrom.taxonomy` reads "N sciences" with N =
    `scienceCount` = 57; the regenerated `docs/BAQARAH_MATH_EXPLANATION_VERIFY.md` matches
    the build's hash and counts (replacing the stale 33 ABSTAIN / 51 sciences /
    `ccbd2044…`).

## 6. Work plan (executed only after approval)

1. Label fix (§8.3): the three "51 sciences" strings in `baqarah_model.py` → dynamic.
2. New module `research/cqrf/ml/e2_sections.py`: pure functions `build_layers`,
   `build_groups`, `build_riwayat`, `build_quantum`, `build_deck`, `build_frameworks`,
   `build_theorems`, `build_agentic`, `build_conflicts`, `build_pi_inputs` — each
   source-or-abstain, each independently importable for tests.
3. Wire into `baqarah_model.py`; schema `E-2.0`; emit
   `research/science/ops/artifacts/output/BAQARAH_MATH_EXPLANATION.json` + `.sha256`.
   Build command: `QURAN_TAFSIRCENTER_DB=$HOME/.cache/tafsir-mcp/quran.db python3
   research/cqrf/ml/baqarah_model.py`. Runtime budget ≈ 90 s (balāgha ≈ 39 s, deck ≈ 7 s,
   `measured_state` ≈ 12 s, v1 baseline 2.3 s, rest ≈ 5 s).
4. Extend `research/cqrf/tests/test_baqarah_model.py`: criteria 1–12 as tests; the 22 v1
   tests stay green; run `python3 -m pytest research/cqrf/tests/test_baqarah_model.py -q`.
5. Regenerate `docs/BAQARAH_MATH_EXPLANATION_VERIFY.md` from the new build.
6. Update `research/cqrf/STATE_OF_THE_ART.md` references (v1 §6 step, still pending).
7. Commit only the above by explicit path on `cqrf/sixteen-layers` — never `git add -A`.

## 7. Explicitly out of scope

- Surahs other than 2.
- Any human-readable rendering (HTML/PDF/PDF views) — none unless separately requested.
- Regenerating `theorem_ledger.json` (pending §8.1), or otherwise resolving any `CONF` entry.
- New raw-data collection, new tafsīr authorship, fatwā, spiritual scoring, meaning vectors.
- Modifying your uncommitted `layers.py`, `AGENTIC_LAYER.md`, `agent/pipeline.py` (read-only
  dependence; `epistemic.py` is committed and read-only here).
- Installing z3-python / joblib; fixing the 2 pre-existing collection errors.
- Changes to the M layer beyond the `CONF-4` pointer.

## 8. Open questions for you (answer inline or by reply)

1. **T9 (§3.1):** (a) carry both grades in E(2) and leave the ledger untouched
   (**recommended now** — nothing is mutated, the conflict is visible), or (b) also
   re-run `python3 -m cqrf.tools.proof_ledger` to regenerate `theorem_ledger.json` from
   current source (mutates a committed data file in favor of the source)?
2. **Riwāyāt source (§3.2):** store **both** `statusLive` and `statusAsRecorded` per verse
   with the two conflicts flagged (**recommended** — the parallel-records rule applied to
   time as well as schools), or pick one side as canonical?
3. **Label fix (§3.3):** approve editing the three hardcoded "51 sciences" strings in
   `baqarah_model.py` to dynamic? (Label-only; the concurrent process may touch the same
   file, so the edit is re-checked at build time.)

## 9. What approval means

Approving this document authorizes building exactly §6 and nothing beyond it. Any deviation
— new sources, new systems, resolving a conflict, extra artifacts — comes back to you first.
