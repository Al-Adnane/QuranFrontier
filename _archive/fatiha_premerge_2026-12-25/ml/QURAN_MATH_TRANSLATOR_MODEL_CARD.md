# QMT-1.0 — Qur'an Mathematical Translator model card

**Artifact:** `research/cqrf/data/quran_math_translator.joblib` (10 MB)
**Metrics:** `research/cqrf/data/quran_math_translator_metrics.json`
**Trained:** 2026-12-12 · **Classifier:** One-vs-rest logistic regression on
TF-IDF word + character features (Arabic + English).
**Split:** by sūrah — train on sūrah numbers not divisible by 5, test on those that are.

## Purpose

Turns a verse into a structured record with three layers:

1. **formalLayer (EXACT)** — Parikh vector, ℓ, α, d = α − ℓ, c(d), slack. Deterministic.
2. **meaningLayer (LEARNED)** — probability profile over the repository's concept
   ontology (49 domains, 22 supported concepts).
3. **sciencesLayer / fieldLayer (DESCRIPTIVE + LEARNED)** — all 51 CQRF fields with their
   measured buckets, plus learned probabilities for the 3 fields that vary by verse
   (asbāb, nāsikh, tajwīd in the current labels).

## Measured test performance (held-out sūrahs)

| head | micro F1 | macro F1 | precision@3 |
|---|---:|---:|---:|
| ontology domains | 0.394 | 0.037 | 0.275 |
| ontology concepts | 0.350 | 0.182 | 0.248 |
| variable CQRF fields | 0.869 | 0.487 | 0.352 |

## Honest limitations

- The ontology labels are **auto-generated in this repository and not
  scholarly-reviewed**. The model learns to reproduce them; it does not validate them.
- The domain head's macro F1 is low because the labels are dominated by a few broad
  domains (physics, medicine, biology) applied to many verses.
- The model does **not** generate tafsīr, issue rulings, score spirituality, or claim
  divine intent. Those are forbidden by `core/guardrails.py`.
- "Meaning into math" here means a **probability profile over written labels and a
  deterministic formal vector** — not a proof, not an interpretation, and not a claim
  that the text's meaning is captured.

## Provenance

- Labels: `data/quran/corpus_extraction/ontology/verse_to_concepts_real.json`
- Corpus: 114 sūrah datasets in `research/cqrf/data/`
- Verse text: Uthmani, verified against Tanzil (0 letter-level differences)
- Transmitted store: `quran_tafsircenter.db` restored via `tafsircenter/tafsir-mcp-data`

## Use

```bash
python3 -m research.cqrf.ml.train_quran_math_translator train
python3 -m research.cqrf.ml.train_quran_math_translator translate 2:255
```
