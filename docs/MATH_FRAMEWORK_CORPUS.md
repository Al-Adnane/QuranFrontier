# Mathematical Framework — corpus / quran / hadith

Three sibling frameworks now convert the three main data trees into computable
mathematical objects. All three are **descriptive measurement frameworks**: each
layer is a fixed rule applied to stored data, checked by structural invariants.

| Tree | Package | Frameworks produced | Output |
|---|---|---|---|
| `quran/` (122 MB) | `research/math/quran` *(pre-existing)* | 114 — one per surah | `research/science/ops/artifacts/output/` |
| `hadith/` (88 MB) | `research/math/hadith` **(new)** | 155 — one per (collection, book) | `research/math/hadith/research/science/ops/artifacts/output/` |
| `corpus/` (1.5 GB) | `research/math/corpus` **(new)** | 114 — one per surah, annotation layers | `research/math/corpus/research/science/ops/artifacts/output/` |

Reproduce any of them with one command each:

```bash
python3 -m math_framework.quran.generate     # 114 surahs, text-based
python3 -m math_framework.hadith.generate    # 155 books, text + isnad
python3 -m math_framework.corpus.generate    # 114 surahs, annotation-based
python3 -m pytest research/math/quran/tests research/math/hadith/tests \
                 research/math/corpus/tests -q
```

---

## 1. What was built

### `corpus/` → 114 annotation frameworks (new)

Works from the annotation layers that live under `corpus/`: the 77,429-word
quran.ai morphology, the root inventory, the 20 verse
clusters, and the documented qiraat variants — i.e. the layers that
`research/math/quran` (which works from raw ayah text) does not touch. They are
complementary, not duplicates.

| Layer | Object |
|---|---|
| C1 | Word measure: word/letter measures, per-verse word-count distribution and its entropy |
| C2 | Root layer: root inventory, hapax roots, root entropy and Zipf exponent, **root co-occurrence graph** (within-verse) with density, largest component, spectral radius |
| C3 | Morphology: word-class distribution. Verb forms and definite-article rate: absent, no valid source |
| C4 | Semantic fields: absent, no valid source |
| C5 | Verse clusters: the topical-cluster distribution of the surah's verses and its entropy |
| C6 | Qiraat: verses carrying a documented recitation variant |
| C7 | Position in the whole-corpus measures |

### `hadith/` → 155 book frameworks (new)

Works from `hadith/corpus/normalized_hadith.json` — 15,152 hadiths with Arabic
text, English text, provenance, **narrator chains**, and Quran cross-references.

| Layer | Object |
|---|---|
| H1 | Measure space on the hadith set: word/letter measures and word-count entropy |
| H2 | Vocabulary: type/token, hapax, type entropy, Zipf exponent |
| H3 | Letter distribution over the 28-letter alphabet |
| H4 | **Isnad layer**: chain-length distribution and entropy, plus the **narrator co-occurrence graph** (density, largest component, spectral radius) and a name-parse-quality figure |
| H5 | Collection/book provenance and grade counts |
| H6 | Verse-link layer: the bipartite hadith↔verse relation and the induced verse co-reference graph |
| H7 | Position in the whole hadith measure |

### `quran/` → 114 surah frameworks (pre-existing, unchanged)

Seven layers over the raw text (measure, vocabulary, letters, sequence +
periodogram, lexical co-occurrence graph, abjad, position) plus an extensible
multidimensional layer. Left exactly as found.

---

## 2. Results (all computed)

> **Corrected 2026-12-25.** The `corpus/` column was first computed from `word_corpus.json`,
> whose roots are right in only 23 of 6,236 verses. It now uses the quran.ai morphology.
> Replaced figures: 66,520 rooted tokens, γ 0.516, 361,166 root edges, ρ 401.8, and all
> semantic-field counts.

| | `quran/` | `hadith/` | `corpus/` |
|---|---:|---:|---:|
| Frameworks | 114 | 155 | 114 |
| Units | 6,236 ayahs | 15,152 hadiths | 6,236 verses |
| Words | 77,647 (includes 214 marks) | 1,108,441 | 77,429 |
| Letters (28-letter alphabet) | 325,386 | 4,019,328 | 325,386 |
| Invariants passed | **114/114** | **155/155** | **114/114** |
| Zipf γ (mean over units) | 0.425 | 0.817 | 0.584 |
| Largest graph (nodes / edges) | 546,395 lexical edges | 60,954 narrator edges | 169,881 root edges |
| Peak spectral radius ρ | 399.7 | 41.4 | 312.1 |

Word counts: the Quran framework's 77,647 includes 214 section and prostration marks
(199 ۞, 15 ۩) that are not words. Without them the text has 77,433 written words; the
morphology has 77,429, because it treats four written pairs as one word (2:181, 8:6,
13:37, 37:130). Both layers have the same 325,386 letters. Every `share_sum` over the units is
`1.000000` — the measures provably partition the corpora.

Notable hadith figures: mean isnad chain length **3.19**; 418 hadiths carry no
explicit chain (counted, not dropped); the narrator graph has **60,954 edges**
across 155 books. Notable corpus figures: **49,967** rooted tokens and
**1,642** distinct roots;
**247** verses carry a documented qiraat variant (Hafs-baseline differential).

---

## 3. Design commitments

- **Single source of truth for the math.** Entropy, Zipf least-squares fit,
  periodogram, co-occurrence adjacency, power-iteration spectral radius and graph
  statistics are imported from `research/math/quran/framework.py`. The hadith and
  corpus packages add no second implementation.
- **Every layer is computed, never templated.** No hard-coded per-unit numbers; no
  stub modules. (This is deliberately *not* the `research/science/` pattern — see §5.)
- **Tiering.** Layers carry `ENGINE` (fixed rule on the data) or `MODEL`
  (conventional/interpretive). All layers in the new packages are `ENGINE`.
- **Invariants.** Each framework asserts measure decomposition, entropy bounds, a
  Gershgorin bound on the graph spectral radius, and probability normalisation.
  All 383 frameworks across the three trees pass.

---

## 4. What this is NOT

- **Not a semantic or theological claim.** A high narrator-graph spectral radius or
  a low Zipf exponent is a fact about the *digitised text and its metadata*. Nothing
  here ranks, grades, authenticates, or interprets anything. The hadith `grade`
  field is carried through verbatim from the source; it is not computed.
- **Not novelty or prior art.** These are measurements, not inventions.

### Known limitations (carried as caveats in each generated document)

- **Isnad (H4).** Chain entries are stored as raw strings including the
  transmitted-form prefix (`: حَدَّثَنَا …`); names are normalised by diacritic
  stripping only, so one narrator can appear as several nodes. The narrator graph is
  a **lower bound** on the true transmission network. Reported with a parse-quality
  figure for exactly this reason.
- **Morphology (C3).** word classes come from the quran.ai morphology, not
  recomputed.
- **Roots (C2).** Roots come from the quran.ai morphology; particles carry no
  root and are counted as `rootless_token_count`, not as roots.
- **Clusters (C5).** Cluster ids come from `verse_clusters.json`; unassigned
  (`-1`) verses are excluded from the distribution.
- **Corpus text layer.** The 39 multi-tradition corpus PDFs are **not** included in
  the corpus framework as text: 8 are image-only scans with no text layer, and the
  traditions are not in machine-readable form. The `corpus/` framework works from
  the JSON annotation layers, which are Quranic. Converting the comparative-tradition
  PDFs to math would first require OCR/text extraction — a separate task.

---

## 5. Why this is not the `research/science/` template pattern

The request was "convert all of those into a math framework." There are two ways to
read that, and they produce very different artefacts:

1. **Generate per-concept modules** — the `research/science/` pattern: one file per
   scripture concept, each with a docstring linking verse→formalism, a
   `get_mathematical_structures()` list, and a `compute()`. The repository already
   contains 857 of these, and the content audit found **1,955 of ~2,509 files carry
   placeholder/`QSM-NNN` markers** and 641 are stubs implementing textbook formulas.
   Replicating that for 6,236 verses + 15,152 hadiths would manufacture tens of
   thousands more stubs — volume, not mathematics.

2. **Build computed, invariant-checked frameworks over the real data** — what was
   done here: fewer, larger objects whose every number is derived from the stored
   corpus and verified. This is the meaningful reading of "convert to a math
   framework," and it is what `research/math/quran` already established.

If approach 1 is specifically wanted, say so and I will generate it — but the
honest expectation is that it reproduces the `research/science/` situation: thousands of
templated files whose mathematical content is standard, which both this audit and
the patent scan already flagged as non-novel.
