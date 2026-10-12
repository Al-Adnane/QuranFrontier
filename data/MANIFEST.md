# Data manifest — heavy files stay in git until LFS is available

Rationale: `data/` is 1.8 GB; git-lfs is not installed in this environment, so
migrating blobs now would corrupt history. Instead this manifest marks every
>5MB tracked file as an LFS candidate. When LFS lands, run:
`git lfs install && git lfs track <patterns below> && git lfs migrate import --include='<patterns>'` — one commit, no content loss.

## LFS candidate patterns (from 2026-10-12 full scan, 76 files >5MB)

```
data/corpus/**/*.pdf          # ~1.3 GB primary-source PDFs (gnostic/jain/mandaean/vedic/…)
data/corpus/*.json            # merged_corpus 42MB, word_corpus 34MB, verses_raw 7.5MB, …
data/corpus/integrations/*.json  # tajweed_layer 18MB
data/quran/corpus_extraction/output/*.json   # complete_corpus 40MB
data/quran/corpus_extraction/data/lookups/*.json  # 7 lookups 5–11MB each
data/quran/corpus_extraction/data/comprehensive/*.json  # complete_word_corpus 20MB
data/quran/data/*.json        # verse_to_hadith_index 8.5MB
data/quran/reference/*        # Study Quran pdf 19MB + txt 8MB
data/quran/indexes/*.json     # comprehensive_corpus_index 6MB
data/_archive/*.tar.gz        # quarantine tarballs (already gitignored, kept on disk)
core/infra/database/*.db      # quran_frontier.db 18MB (regenerable via create_db.py)
core/infra/data/**/*.json     # normalized_quran 5MB (regenerable via update_normalized_data.py)
core/hadith/corpus/*.json     # normalized_hadith 38MB (regenerable via corpus_merger.py)
core/hadith/data/**/*.json    # all_extractions 17MB, mathematical_extractions 5MB
research/cqrf/data/*.json     # surah_002 CQRF 6MB (regenerable)
research/science/artifacts/output/*.json  # tafsir_spans 5–18MB (regenerable)
research/science/artifacts/reports/*.json # Math_Ledger 9MB, Math_Content_Map 19MB (regenerable)
```

## Regenerable vs primary

* Regenerable (scripts exist, LFS optional): all `*.json` above — rebuild with
  `core/infra/etl/`, `research/cqrf/tools/fetch_tafsir.py`, `generate_embeddings.py`.
* Primary sources (LFS required): `data/corpus/**/*.pdf` — no rebuild path, keep bytes.
