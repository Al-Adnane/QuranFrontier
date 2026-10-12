# corpus_conversation — conversation grounded in the primary sources

Retrieves real passages from the repository's primary-source corpus, audits
them with the repository's own engines, and returns an answer in which every
quoted line carries a citation and a confidence.

## What it reads

| Source | Count | File |
|---|---|---|
| Quran (Arabic + English) | 6,236 verses | `corpus/normalized_quran_searchable.json` |
| Hadith (Bukhari + Muslim, Sahih) | 15,152 narrations | `hadith/corpus/normalized_hadith.json` |
| Tafsir (Arabic commentary) | 50,000 entries | `corpus/normalized_tafsir.json` |

## How it works

1. **Retrieve** — TF-IDF over an inverted index with an exact-phrase bonus.
   Arabic is diacritic-stripped, alif-folded and lightly stemmed, so
   `الصبر` retrieves `الصَّابِرِين`.
2. **Audit** — each passage is scored by the repository's
   `ClaimProvenanceEngine` (authority x recency x interpretation confidence).
3. **Fuse** — the unified math model combines the provenance and reasoning
   chains with a corroboration-breadth term.
4. **Gate** — a relevance gate refuses to report confidence unless the
   retrieved passages actually cover the question's content words.
5. **Compose** — quote the sources verbatim with citations and a tier.

## Usage

```python
from corpus_conversation import ConversationEngine

engine = ConversationEngine()
answer = engine.ask("What does the Quran say about patience and prayer?")
print(answer.render())

# or search directly
for p in engine.corpus.search_verses("charity", limit=5):
    print(p.ref, "|", p.text[:80])
```

## Honest limitations

These are real constraints, not disclaimers to be waved away:

- **Lexical, not semantic.** Retrieval is TF-IDF over tokens. A question whose
  vocabulary happens to overlap religious text ("interest", "rates") can still
  surface verses. The coverage gate suppresses *confidence* in these cases
  rather than pretending the match is meaningful.
- **Not a fatwa machine.** This retrieves and cites. It does not reason about
  legal rulings, and its output must not be used as religious authority.
- **Arabic stemming is shallow.** Prefixes/suffixes are stripped by rule; a
  full morphological stemmer (e.g. Buckwalter/ISRI) would do better. Some
  vocalised forms may not match.
- **Hadith numbering is uneven.** 563 records have `hadith_number == 0`; those
  are cited by their unique record id instead, which is stable but not the
  printed in-book number.
- **Tafsir is loaded but not surfaced by default**, because commentary is
  interpretation rather than primary text; it is available via
  `corpus.search(..., sources=("tafsir",))`.

## Tests

```bash
python3 -m pytest corpus_conversation/tests -q          # ~3 min (loads corpus)
python3 -m pytest corpus_conversation/tests -q -m "not slow"
```