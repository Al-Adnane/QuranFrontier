# Result: wire, merge, clean

**Built 2026-12-25 at 06:02**, on Adnane's approval of the corrected `SPEC_MERGE_AND_CLEAN_2026-12-25.md`. Not committed.

**About that spec file.** Another session rewrote it at 06:02:45, just after this build. Its wire, merge, preserve and clean decisions match what was built. Its sections 7 and 10 also contain a separate plan (`quran_master_model.py`, checks C1 to C9, commits). That plan was not in the approved version, and nothing from it was built here.

## What changed

- **Wired:** 13 applied aggregators, through one loader (`research/science/applied/model_loader.py`); the corpus function; the `analyse` command.
- **Merged:** five analysis files, three networks, eight coin functions (`research/cqrf/ml/coins.py`), 32 extraction agents (`extraction/agent.py`) with their coordinator, and the older translator (`FORMAL_DETAIL` in `quran_semantic_interlingua.py`).
- **Moved, not deleted:** 33 files, to `_archive/merge_2026-12-25/replaced/`. Copies of all 126 originals, with hashes, are in `_archive/merge_2026-12-25/before/`.

## Checks

| Check | Result |
|---|---|
| CQRF and qmath | 825 passed, 3 skipped, 0 failed (20 are new, in `research/cqrf/tests/test_merged_modules.py`) |
| `research/science` | 555 passed, 3 failed, 1 collection error: the same as before |
| Ontology | 274 passed, 1 failed (`test_run_writes_output_file`, which also failed before) |
| Router and adapter | 22 passed |
| Aggregators | 18 of 39 model runs work, up from 0; 8 of 13 report ready, the other 5 have no model left |
| Corpus function | 69 return data, up from 1 |
| Files that do not compile | 1: `quran_corpus_object.py`, an unfinished draft kept as planned |

## Limits

- The three networks were checked for imports only, using a stand-in for `torch`.
- The agents were tested with a fake extractor. No live extraction was run.
- The older translator's typed predicates were unique too, so all of its content was carried over. Its state machine now reaches the output; a key-name typo had always hidden it.

## Corrected: wrong verse counts

`data/quran/corpus_extraction/extraction/verse_mapping.py` counted 6,302 verses instead of 6,236. `complete_corpus.json` and the repo's other table (`data/quran/verse_extraction/verse_mapping.py`) agree with each other and differed from it on nine surahs:

| Surah | 57 | 58 | 59 | 60 | 95 | 99 | 101 | 103 | 108 |
|---|---|---|---|---|---|---|---|---|---|
| Before | 50 | 40 | 34 | 37 | 5 | 6 | 3 | 4 | 8 |
| Corpus | 29 | 22 | 24 | 13 | 8 | 8 | 11 | 3 | 3 |

Corrected on Adnane's approval, 2026-12-25. Both tables now agree on all 6,236 verses. Only the extraction agents use this table; `agent.py` still refuses to run if the total is ever not 6,236.
