"""One place that resolves the transmitted-sciences store path.

The store (`quran_tafsircenter.db`, ~223 MB) is not committed. It may live in the
repository's `data/external/` or anywhere else, so `QURAN_TAFSIRCENTER_DB` overrides the
default. Every reader imports `TAFSIR_DB` from here instead of repeating the path, so the
whole framework points at one store or none.
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

#: The resolved store path. Read-only consumers must still check `is_file()`: an absent
#: store is a named gap, never a zero.
_DEFAULT = ROOT / "data" / "external" / "quran_tafsircenter.db"
_CACHE = Path.home() / ".cache" / "tafsir-mcp" / "quran.db"
TAFSIR_DB = Path(
    os.environ.get("QURAN_TAFSIRCENTER_DB")
    or (_DEFAULT if _DEFAULT.is_file() else _CACHE if _CACHE.is_file() else _DEFAULT)
)
