"""Path setup for the cqrf test suite.

The cqrf tools import each other by bare module name (``proof_ledger``,
``render_pdf``, …) because they were originally run from inside ``tools/``.
After the repository reorganisation they live in ``research/cqrf/tools/``, so
add that directory to ``sys.path`` for the tests that import them directly.
"""
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[3]      # repo root
_TOOLS = _ROOT / "research" / "cqrf" / "tools"
for p in (_ROOT, _TOOLS):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))


def pytest_configure(config):
    """Register markers used here, so `-m "not slow"` works when the root config is not read."""
    for marker in ("slow: needs the full corpus or a multi-minute replay",
                   "corpus: needs a store listed in STORES.json"):
        config.addinivalue_line("markers", marker)
