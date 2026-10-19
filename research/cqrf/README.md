# CQRF — Computational Qur'anic Research Framework (v1.1)

Auxiliary research tool for **computational indexing, concordance and cross-referencing**
of Qur'anic text. It does **not** constitute tafsir, generate rulings, or formalize divine
intent. (Qur'an 18:109; 31:27.)

## Authority hierarchy

| Level | Content | Status |
|---|---|---|
| 1 | Primary sources — the Qur'anic text (with the ten canonical readings) | source |
| 2 | Classical scholarship — tafsir references, naskh, Study Quran | source, its own authority |
| 3 | Methodology — balāgha, speech act, executable logic, residual Ω | reading |
| 4 | Auxiliary computational tools — counts, Abjad, embeddings | **assistive only** |

Tools assist research; they do not generate religious knowledge. Certainty derives from
the source, not from measurability.

## Install & run

```bash
python3 -m pytest cqrf/tests -q        # 62 tests
python3 -c "from cqrf import calculate_abjad; print(calculate_abjad('الم'))"

# data sources (the only networked step; writes pinned files the build reads offline)
python3 -m cqrf.tools.fetch_qurancom 2               # Uthmani text + Ibn Kathir tafsir
python3 -m cqrf.tools.fetch_morphology 2             # word roots/lemmas over quran.ai MCP
python3 -m cqrf.tools.fetch_tafsir 2                 # Level-2 store: 4 works + asbab, verbatim
python3 -m cqrf.tools.build_corpus 2                 # offline, reproducible, hashed
```

**The mathematics is specified, with proofs, in [`MODEL.md`](MODEL.md).** Every quantity
in a record is a value of a stated map, tagged in a derived/authored ledger; the eight
propositions the model rests on each name the test that checks them. Start there before
reading any number this package emits.

## Data sources

Two quran.com surfaces are wired in (`core/qurancom.py`). Both are **fetch-only**: they
retrieve transmitted text and never generate tafsīr or morphology.

| Surface | Transport | Provides |
|---|---|---|
| `api.quran.com` v4 | REST (JSON) | Uthmani text, translations, Ibn Kathīr tafsīr as citations |
| `mcp.quran.ai` | MCP streamable-HTTP | **word morphology**, **20 classical tafsīr editions**, asbāb al-nuzūl, search, metadata |

`mcp.quran.ai` exposes **26 tools**. Two matter most here: `fetch_word_morphology` gives
root/lemma/POS that REST v4 does not carry, and `fetch_tafsir` reaches **20 classical
works** — al-Ṭabarī, al-Qurṭubī, al-Kashshāf, Ibn ʿĀshūr, al-Biqāʿī, al-Wāḥidī's *Asbāb
al-Nuzūl*, and more. Level 2 is built from it: every verse carries four located
citations with a URL and a content SHA-256, and the verbatim text (≈8.9 M characters) is
stored in `research/science/ops/artifacts/output/tafsir_spans_*.json`. **No tafsīr is generated or paraphrased.**

quran.com does **not** expose qirāʾāt, so the twenty-riwāya model carries `unverified`
where no source exists rather than assuming agreement.

**Security posture (enforced, not documentary).** Every request is validated before a socket
opens: HTTPS only; host must be on an explicit allow-list (`api.quran.com`, `mcp.quran.ai`);
loopback / private / link-local / reserved addresses are rejected as literals **and** as
resolved addresses (DNS-rebinding defence); redirects are refused; port is pinned to 443.
Results are cached under `data/cache/` so builds stay offline. `tests/test_qurancom.py`
covers each rule, including the rebinding case.

## The pinned convention (important)

**Dagger alif (U+0670) is stripped** — it is a combining mark. So `ذَٰلِكَ` is **3**
letters, and **2:2 is 26 letters / Abjad 2220**. Two distinct metrics are reported and
never conflated:

- `count_letters_sigma28(text)` — canonical letter count (Σ₂₈)
- `count_chars_uthmani(text)` — all non-whitespace characters (letters **and** diacritics)

This reconciles the earlier divergence (a draft that counted the dagger alif gave 28/2222).

## Guardrails (enforced, not documentary)

`to_dict()` runs the guardrails before returning; a payload that quantifies the sacred
raises `EpistemologicalViolationError`:

```python
from cqrf import assert_epistemologically_safe, EpistemologicalViolationError
assert_epistemologically_safe({"ok": 1})                 # True
assert_epistemologically_safe({"barakah_score": 0.9})    # raises
```

Blocked: `barakah_score`, `hidayah_index`, `taqwa_measurement`, `numerical_miracle_score`,
`divine_intent_code`, `tafsir_replacement`, `omega_scalar`, and pattern matches. The
residual Ω is **categorical only** (maximal/high/present/low/none/unmeasured); a numeric
Ω raises. Every Level-4 block must carry a disclaimer.

## Layout

```
cqrf/
├── core/  normalizer.py abjad.py guardrails.py models.py indexer.py concordance.py
│          classical_sources.py retrieval_agent.py lexicon.py qurancom.py model.py
├── data/  sample_cqrf.jsonld  surah_002_1_286_cqrf.json  cache/
├── database/ schema.sql            # PostgreSQL, parameterised queries only
├── tools/ build_corpus.py fetch_qurancom.py fetch_morphology.py fetch_tafsir.py
└── tests/ test_cqrf.py test_dataset.py test_qurancom.py test_model.py
```

## Deliberately NOT included

- No tafsir generation, no rulings, no fatwa.
- No numeric quantification of spiritual states.
- No claim that vector similarity indicates divine intent.
- Cross-sectarian commentary requires the source text (quoted with attribution), never invented.

License: CC BY-NC-SA 4.0.
