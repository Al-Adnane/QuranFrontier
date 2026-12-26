"""Gates for tests that need a store not in git.

`data/external/quran_tafsircenter.db` is 234 MB and is not committed. A clone without it
cannot pass the tests that read per-word qirāʾāt, iʿrāb, rasm or tafsīr, so those tests must
say *skipped, reason: corpus absent* rather than fail — a red suite for a missing download is
not a signal, it is noise that hides the real failures.

`STORES.json` names how to obtain it; `store_manifest --verify` reports its digests. When the
file is present these tests run unchanged, which is the only state in which they mean anything.
"""
from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
from research.cqrf.core.store_paths import TAFSIR_DB as CORPUS_DB  # noqa: E402
TAFSIR_APP = ROOT / "research" / "data" / "tafsir_app"

requires_corpus = pytest.mark.skipif(
    not CORPUS_DB.exists(),
    reason="corpus: data/external/quran_tafsircenter.db not present (obtain: see STORES.json)",
)
requires_tafsir_app = pytest.mark.skipif(
    not TAFSIR_APP.exists(),
    reason="corpus: research/data/tafsir_app not present (obtain: fetch_tafsir_app)",
)
