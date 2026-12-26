# Specification & Verification Document — al-Baqarah as a Mathematical Object

**Status:** DRAFT — awaiting Adnane's approval. Nothing in this document is built.
**Date:** 2026-12-13 · **Branch:** `cqrf/sixteen-layers`
**Scope:** Sūrat al-Baqarah only (2:1–2:286), as the reference instance of the general object.

---

## 1. The deliverable, in one sentence

A **mathematical explanation object** `E(2)` for Sūrat al-Baqarah: a typed, provenance-bearing, deterministic mathematical object in which every verse is translated/explained **through every Islamic science of exegesis that has evidence available in the held sources**, such that a reader who knows only mathematics — no Arabic, no fiqh, no tafsīr — can read it, query it, and refuse to conclude what it does not contain.

"Explanation in math" does **not** mean a paraphrase of tafsīr in English. It means the explanation is encoded as typed objects, relations and measured predicates, where every assertion is either (a) computed from the text, (b) backed by a locator into held source material, or (c) explicitly `ABSTAIN`. There is no fourth possibility.

## 2. What is measured today (figures with sources)

Measured 2026-12-13 on this machine against `~/.cache/tafsir-mcp/quran.db` (read-only; 223 MB, `tafsir-mcp` store) unless noted otherwise:

| Quantity | Value | Source |
|---|---|---|
| Verses in al-Baqarah | 286 | `ayah_content_tajweed` / `QuranTafseer` count for surah 2 |
| Words (iʿrāb / ṣarf / qirāʾa rows) | 6,117 | `word_content_irab`, `word_content_sarf`, `qeraat_info`, surah=2 |
| Tafsīr spans held, surah 2 | 6 × 286 verses (100%): Ṭabarī, Ibn Kathīr, al-Baghawī, al-Saʿdī, al-Muyassar, plus `QuranTafseer` (abridged mukhtaṣar; trilingual en/ar/bn; attribution **unverified — not assumed**) | `tafsir_tabary|katheer|baghawy|saadi|moyassar|QuranTafseer` (counted 2026-12-13) |
| Tawjīd text per verse | 286 / 286 | `ayah_content_tajweed` |
| Asbāb al-nuzūl entries | 32 verses (of 286) with content | `ayah_content_nozool` |
| Islamic sciences in taxonomy | 51 (`TAXONOMY`) | `research/cqrf/core/discipline_map.py` |
| Classical corpus records | 1,075 (0 errors) | rebuilt 2026-12-12 |
| Text integrity | 0 letter-level diffs vs Tanzil 1.1 Uthmani | verified 2026-12-12 |
| Per-verse CQRF record | `surah_002_1_286_cqrf.json` (levels 1–4 + layers, wordSciences, ayahSciences) | `research/cqrf/data/` |
| Reference object built on Baqarah | `BAQARAH_INTERLINGUA.json` (286 verses, 10,287 nodes, 46,733 edges, 51 science nodes, deterministic signature, validated) | `output/BAQARAH_INTERLINGUA.json` + `quran_interlingua.py` |
| Whole-corpus CQRF tests | 503 passed / 3 skipped (after store restore) | pytest |

## 3. Known conflicts and constraints (must not be silently resolved)

1. **`quran_math_translator.py` is rejected.** It was trained on auto-generated ontology labels and produced nonsense "meanings". It is not an input to this work.
2. **The repo's auto-generated ontology** (`data/quran/corpus_extraction/ontology/*`) is meaning-free and is evidence for nothing.
3. **Hand-coded propositions** in `BAQARAH_SEMANTIC_INTERLINGUA.json` were written by me, not sourced. They may be reused only after each is re-anchored to a source locator, or dropped to `ABSTAIN`.
4. **Per-school records stay parallel and are never averaged** (naskh, fawāṣil, qirāʾāt). The object stores each school's position side-by-side; it never emits a consensus fatwa.
5. **The 51-science taxonomy is a measurement instrument, not a claim that all 51 are coverable.** Several are `absent`/`declared_only` corpus-wide (e.g. Kayfiyyat al-Waḥy, Shawādhdh). For al-Baqarah they will be `ABSTAIN` with reason, not filled.
6. **"100%" is defined as an honesty invariant** (§5), not as "all of human tafsīr is inside the object" — no finite artifact can hold that. What 100% means here: every one of the 286 verses is present, every one of the 57 sciences is represented with a measured status, and **every emitted claim is either sourced or explicitly `ABSTAIN`**. Zero exceptions.
7. **No generated tafsīr, no fatwā, no spiritual scoring** (`core/guardrails.py` forbids these). The object reports what sources say, with locators; it never says what the verse "means" simpliciter.
8. **Concurrency:** another process edits this tree. Commits only by explicit path on `cqrf/sixteen-layers`; never `git add -A`.
9. Store path: tafsir store resolves via `QURAN_TAFSIR_DB`-style config in `core/store_paths.py` (defaults to `~/.cache/tafsir-mcp/quran.db`); the repo holds no DB.

## 4. The object, defined

`E(2) = (V, W, S, X, Π)` where:

- **V** — 286 verse nodes. Payload: verse key; Uthmani text (Tanzil-verified); level-1/2/4 measures already computed in `surah_002_1_286_cqrf.json` (ℓ, α, d = α−ℓ, counts, roots, parikh, abjad); revelation type; reading; waqf/fawāṣil/naskh/mutashābih/uṣūl-form layers.
- **W** — 6,117 word nodes. Payload: iʿrāb, ṣarf, rasm, qirāʾa, word statistics — each with store locators.
- **S** — 51 science nodes (from `TAXONOMY`), each carrying its **measured status for surah 2**: `covered | partial | declared_only | absent`, computed from the held sources, never asserted.
- **X** — the explanation set. Each element is a claim:
  `(verse_key, science, proposition_typed, evidence*)` where `evidence = (store, table, locator, content_hash)` and `proposition_typed` is one of:
  `FACTUAL(computed-from-text)` · `ATTRIBUTED(source_id, verbatim_span_ref)` · `ABSTAIN(reason)`.
  No free-text assertion exists outside these three constructors.
- **Π** — provenance: every atomic payload carries `(store, locator, sha256)`. The whole object carries a deterministic build hash (sorted keys, stable ordering) — rebuilding twice must produce the identical hash.

A math-only reader interacts with E(2) through typed queries only, e.g.: *"for verse v, return {s ∈ S : status(s,v) ≠ absent}"*; *"return all claims with evidence in store K"*; *"return every ABSTAIN with reason"*. There is no prose entry point.

Reference implementation substrate (to be extended, not replaced): `research/cqrf/ml/quran_interlingua.py` (graph types, signature, guardrails) fed by `surah_002_1_286_cqrf.json` + the tafsir store + `discipline_map.TAXONOMY`.

## 5. Success criteria (the "100%", made checkable)

1. **286/286 verses** present in E(2), keyed 2:1…2:286, text hash-matching the verified Tanzil corpus.
2. **51/51 science nodes** present; each carries a measured surah-2 status with a one-line evidence note (store + count), derived, not asserted.
3. **Claim audit = 100%:** every claim in X is `FACTUAL` (recomputed & matching), `ATTRIBUTED` (locator resolves to a non-empty store row), or `ABSTAIN(reason)`. The verifier hard-fails on any other claim. Zero generated tafsīr.
4. **Per-school parallelism:** where schools differ (naskh, fawāṣil, qirāʾāt), all held positions are stored side-by-side; nothing is merged or averaged.
5. **Determinism:** two consecutive builds → identical object hash; `pytest` green; `assert_epistemologically_safe` passes on every emitted record.
6. **Coverage report** (`docs/BAQARAH_MATH_EXPLANATION_VERIFY.md`): per-science table for surah 2 with counts (e.g. tafsīr 6×286, word-level 6,117, asbāb 32), plus the complete ABSTAIN register.
7. **No religious overreach:** the object never emits rulings, preferences between schools, or spiritual evaluation — enforced by guardrails + review of the verifier.

## 6. Work plan (executed only after approval)

1. `research/cqrf/baqarah_explanation/` (or a single module under `research/cqrf/ml/`, per your preference): builders for V, W, S, X, Π from existing stores — no new raw data collection.
2. `tests/test_baqarah_explanation.py`: the §5 checks as tests.
3. Emit `research/science/ops/artifacts/output/BAQARAH_MATH_EXPLANATION.json` + `.sha256`.
4. Write `docs/BAQARAH_MATH_EXPLANATION_VERIFY.md` with the measured tables.
5. Update `research/cqrf/STATE_OF_THE_ART.md` + `docs/OPEN_SOURCE_GAP_CLOSURE.md` to reference E(2) honestly.
6. Commit only the above, by explicit path, on `cqrf/sixteen-layers`.

## 7. Explicitly out of scope

- Surahs other than 2 (the object is defined so they can follow, but they are not built now).
- Any human-readable rendition/PDF/HTML (can be added later as a separate, optional view).
- Any new tafsir authorship, any fatwā, any spiritual scoring, any "meaning vector".
- Machine training of any model.
- Deleting or reworking the rejected artifacts' replacements already deleted (see git status; scratch removed on your instruction 2026-12-13).

## 8. Open questions for you (answer inline or by reply)

1. **Output form** — JSON object + spec + tests only (recommended), or do you also want a minimal human-readable rendering later?
2. **Claim depth** — is `ATTRIBUTED(source, locator)` + structured proposition enough as "explanation", or do you also want each claim's proposition expressed as a formal predicate (e.g. SMT-LIB fragment as in `logicSmt2`)? (Recommend the former; full FOL paraphrase of 1,716 tafsīr spans would fabricate meaning.)
3. **Sources in scope** — the six held tafsīr stores (Ṭabarī, Ibn Kathīr, al-Baghawī, al-Saʿdī, al-Muyassar, `QuranTafseer` abridged-mukhtaṣar, attribution unverified) + `classical_corpus.json` + word-level stores (iʿrāb / ṣarf / rasm / qirāʾa / tajweed / nozūl). Anything you want excluded or added (e.g. a specific tafsīr you own)?
4. **Naming/location** — is `BAQARAH_MATH_EXPLANATION.json` + the verifier acceptable, or do you want it named as "the model" (e.g. `QURAN_MATH_EXPLANATION_BAQARAH.json`)?

## 9. What approval means

Approving this document authorizes building exactly §6 and nothing beyond it. Any deviation (new sources, new verses, extra artifacts) comes back to you first.
