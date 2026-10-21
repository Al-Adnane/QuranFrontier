#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Repository-root resolver for the math framework.

Instead of hardcoded ``parents[N]`` depth counts (which break silently whenever
a file moves), this module walks up from ``__file__`` until it finds a repo
marker (``.git`` or ``pyproject.toml``).  Every module in
``research/math/quran/`` imports ``repo_root`` from here so path resolution is
single-sourced and move-safe.
"""

from __future__ import annotations

from pathlib import Path

_MARKERS = (".git", "pyproject.toml")


def repo_root(start: Path | None = None) -> Path:
    """Walk up from *start* (default: this file's parent) until a repo marker
    is found, then return that directory.

    Raises :class:`FileNotFoundError` if no marker exists anywhere up the
    tree — never silently returns a wrong directory.
    """
    here = (start or Path(__file__)).resolve()
    for candidate in [here, *here.parents]:
        if any((candidate / m).exists() for m in _MARKERS):
            return candidate
    raise FileNotFoundError(
        f"no repo marker {_MARKERS} found above {here}; "
        "are you running inside the QuranFrontier checkout?"
    )


# Convenience aliases for the two real data roots, resolved once at import.
ROOT: Path = repo_root()
DATA_QURAN: Path = ROOT / "data" / "quran"
DATA_CORPUS: Path = ROOT / "data" / "corpus"
CORPUS_EXTRACTION: Path = DATA_QURAN / "corpus_extraction"
COMPREHENSIVE: Path = CORPUS_EXTRACTION / "data" / "comprehensive"
LOOKUPS: Path = CORPUS_EXTRACTION / "data" / "lookups"
ARTIFACTS_OUT: Path = ROOT / "research" / "science" / "ops" / "artifacts" / "output"

__all__ = ["repo_root", "ROOT", "DATA_QURAN", "DATA_CORPUS", "CORPUS_EXTRACTION", "COMPREHENSIVE", "LOOKUPS", "ARTIFACTS_OUT"]
