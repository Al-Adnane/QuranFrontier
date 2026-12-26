# CQRF — Computational Qur'anic Research Framework

**An auxiliary research index over the Qur'an, built to say what it does not know.**

This package contains the model, the corpus, the verbatim classical sources it cites, the
tests that hold it honest, and the open-problem probes it can support. It does **not**
contain tafsīr, rulings, or any claim about divine intent. One rule governs everything
here:

> **Source it or mark it absent. Never supply a value where the evidence is silent.**

---

## What is in the box

| path | what it is |
|---|---|
| `cqrf/` | the package: model, layers, guardrails, tools, tests |
| `MODEL.md` | the model's specification — 10 propositions with proofs, and its declared limits |
| `ALGORITHM.md` | **the algorithm**: source-or-absent, its seven gates, and the three laws the eighteen failures taught |
| `THEOREM.md` | **the one mathematical result**: P10 was **false**; the corrected theorem (injectivity ⟺ unique Eulerian path), its proof, its witnesses, and its verification |
| `data/surah_NNN_*_cqrf.json` | **114 surahs, 6,236 verses**, one record per verse, four levels each |
| `data/quran_index.json` | per-surah, per-layer coverage — what is present and what is honestly absent |
| `data/open_problems.json` | the open-problem scan register and the probe results |
| `data/chapters.json` | pinned chapter metadata (revelation place is *read*, never asserted) |
| `data/math_problems.jsonl` | the model's propositions as Lean-4 problem statements |
| `data/formalization.json` + `data/smt/*.smt2` | **formal verification**: 4 SMT-LIB2 queries, re-dischargeable with any solver |
| `data/source_mining.json` | **the tradition's cross-reference graph** (2,750 edges mined from the commentary) + a **root concordance** (1,642 roots) |
| `data/dimension_matrix.json` | **every dimension** (18 declared: 12 with data, 6 named absent) as a verse × dimension multiplex |
| `research/science/ops/artifacts/output/tafsir_spans_*.json` | **verbatim** classical commentary with locators and SHA-256 |
| `research/science/ops/artifacts/output/qurancom_morphology_*.json` | word-level morphology (root, lemma, POS) |
| `research/science/ops/artifacts/output/quranai_grounding_rules.md` | the source API's own grounding rules, stored verbatim |
| `research/science/ops/artifacts/output/CQRF_v5_BAQARAH_002_1-10.pdf` | the rendered index for al-Baqarah 2:1–10 |
| `corpus/`, `research/science/ops/artifacts/output/*.json` | the **build inputs**, at the paths the builder expects — so an extracted package can REBUILD, not merely be read |
| `MANIFEST.json` | every file with size and SHA-256 |

## The layers actually implemented

| layer | mathematics | status |
|---|---|---|
| L1 textual | text, qirāʾāt tri-state, sourced revelation place | complete (6,236) |
| L2 classical | located citations with locators + SHA; measured reception | 17 of 114 surahs |
| L3 methodology | cited rhetoric; Ω as a position catalogue; per-claim dalālah | where L2 exists |
| L4 structural | ν, π, S_letter, Parikh, the n-gram lift Φ_n, Abjad | complete (6,236) |
| **L4 morphological** | **ρ, π_R, root bigrams** — the same algebra one level up | complete (6,214 roots) |
| contrast | corpus-frequency and permutation nulls | complete |
| word combinatorics | squares, runs, max exponent, palindromes, abelian squares | complete |
| quantum information | density matrix, von Neumann entropy, purity, spectral gap, fidelity, CHSH | complete |
| reception | coverage status, per-discipline silence | complete |
| open-problem probes | P1–P10, Brouwer, sunflower, Frankl, Sidon | complete |
| **formal verification** | SMT-LIB2 queries discharged by Z3 | **54.5%** of claims; the rest named |
| **source mining** | cross-references and root concordance derived from the retrieved sources | complete for what is retrieved |

## Reproduce

```bash
python3 -m pytest cqrf/tests -q          # 139 tests
python3 -m cqrf.tools.build_corpus --all # rebuild all 114 surahs from data/
python3 -m cqrf.tools.render_pdf 2 1 10  # re-render the example PDF
python3 -m cqrf.tools.formalize          # re-discharge the SMT claims
python3 -m cqrf.tools.mine_sources       # mine cross-references + root concordance
z3 cqrf/data/smt/chsh_classical_bound.smt2   # independent check: unsat = proved
```

The build is offline. Every dataset carries a content SHA-256 (excluding per-record
timestamps), so a rebuild can be verified.

## What this framework refuses to do

- **No generated tafsīr**, no paraphrased commentary. Level 2 holds *retrieved* text.
- **No spiritual scores.** Barakah, īmān, taqwā are not quantifiable here and are blocked
  at runtime by `assert_epistemologically_safe`.
- **No exhaustiveness claim.** The Qur'an's meanings are inexhaustible (18:109, 31:27);
  a completeness claim would be theologically wrong. Scope is declared per discipline.
- **No fabricated defaults.** A reader with no source is `unverified`, not `agrees`. A
  naskh determination with no source is `Unassessed`. An unfetched layer is `unfetched`.
  A non-lexical verse has an *undefined* embedding, not a noisy one.

## Declared limits (measured, not glossed)

| limit | state |
|---|---|
| L2 tafsīr breadth | **17 of 114 surahs** — the rest are `EPISTEMIC_SILENCE`, not filled |
| L4 embedding | surah 2 only — needs labelled centroids; inventing them elsewhere would be fabrication |
| qirāʾāt | 11 verses; no wired tool exposes them |
| ʿulūm al-Qurʾān | 6 of 10 essential disciplines; 12 of 20 absent, each with its reason |
| "quantum" | **mathematics only** — quantum information theory on text. No verse is a quantum system. |
| exhaustiveness | **not claimed, and not possible** (18:109) |
| formal proofs | **54.5% of claims** are machine-checked (Z3/SMT-LIB2); the other five are **unformalized** — word-level claims that need Lean, disclosed rather than implied |

## Provenance

Text from `corpus/verses_raw.json` (≡ `api.quran.com` Uthmani) and the quran.ai MCP.
Classical commentary retrieved verbatim over the MCP from al-Ṭabarī, al-Qurṭubī,
al-Zamakhsharī, Ibn Kathīr, al-Jalālayn, al-Biqāʿī, Ibn Qutaybah and al-Wāḥidī, each
stored with a citation URL, a locator and a content hash. Theological review of the
framework's boundaries was provided through ansari.chat.

License: CC BY-NC-SA 4.0.
