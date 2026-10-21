#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Repository-root resolver shared by all research/math sub-packages.

Walk up from ``__file__`` until a repo marker (``.git`` or ``pyproject.toml``)
is found.  Every module under ``research/math/`` should import ``repo_root``
from here instead of using hardcoded ``parents[N]`` depth counts.
"""

from __future__ import annotations

from pathlib import Path

_MARKERS = (".git", "pyproject.toml")


def repo_root(start: Path | None = None) -> Path:
    here = (start or Path(__file__)).resolve()
    for candidate in [here, *here.parents]:
        if any((candidate / m).exists() for m in _MARKERS):
            return candidate
    raise FileNotFoundError(
        f"no repo marker {_MARKERS} found above {here}; "
        "are you running inside the QuranFrontier checkout?"
    )


ROOT: Path = repo_root()

__all__ = ["repo_root", "ROOT"]
