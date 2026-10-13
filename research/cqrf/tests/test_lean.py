"""Run the Lean formalisation when a toolchain is present.

Skipped when `lean` is absent — the honest behaviour, since the claim is only
machine-complete *where the kernel actually checked it*.
"""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

from research.cqrf.core.model import SIGMA28

# All Lean proofs were consolidated into research/math/formal/ (parents[2] = research/).
_FORMAL = Path(__file__).resolve().parents[2] / "math" / "formal"
LEAN = _FORMAL / "DeckKernel.lean"
LEAN_IMAGE = _FORMAL / "Sigma28Image.lean"


def _code(src: str) -> str:
    """Strip Lean comments before checking for `sorry`.

    A first version asserted the STRING 'sorry' was absent, and failed on the file's own
    comment 'no `sorry`'. The claim is about the tactic, not the word.
    """
    src = re.sub(r"/-.*?-/", "", src, flags=re.S)     # block comments
    return re.sub(r"--[^\n]*", "", src)               # line comments


def _lean() -> str:
    found = shutil.which("lean")
    if found:
        return found
    cand = Path.home() / ".elan" / "bin" / "lean"
    return str(cand) if cand.exists() else ""


@pytest.mark.skipif(not _lean(), reason="no Lean toolchain installed")
def test_lean_formalisation_checks():
    """The refutation is machine_complete only if this actually passes.

    `lean` exits non-zero on any error or `sorry`; the file contains no `sorry`.
    """
    r = subprocess.run([_lean(), str(LEAN)], capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, f"lean failed:\n{r.stdout}\n{r.stderr}"
    assert "sorry" not in _code(LEAN.read_text(encoding="utf-8")), "no sorry is permitted"
    assert "error" not in (r.stdout + r.stderr).lower(), r.stdout + r.stderr


@pytest.mark.skipif(not _lean(), reason="no Lean toolchain installed")
def test_sigma28_image_formalisation_checks():
    r = subprocess.run([_lean(), str(LEAN_IMAGE)], capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, f"lean failed:\n{r.stdout}\n{r.stderr}"


def test_sigma28_image_abjad_table_matches_our_source_of_truth():
    """The table in the Lean file must be a projection of cqrf/core/abjad.py.

    A circulating proposal hardcoded the right SET but the wrong INDEXING (ascending
    al-Hisab order instead of Abjad alphabet order) — index 2 was 3 where our ت is 400.
    """
    from research.cqrf.core.abjad import ABJAD_MASHRIQI
    ours = [ABJAD_MASHRIQI[c] for c in SIGMA28]
    src = LEAN_IMAGE.read_text(encoding="utf-8")
    for i, v in enumerate(ours):
        assert f"{i} => {v}" in src, f"index {i} should map to {v}"


def test_lean_source_present_and_selfcontained():
    src = LEAN.read_text(encoding="utf-8")
    assert "import Mathlib" not in src, "the file must be self-contained"
    assert "sorry" not in _code(src)
    # the refutation and the kernel sizes must be stated as theorems
    for t in ("phi_three_not_injective", "same_deck", "kernel_size_w1",
              "reversal_in_kernel", "distinct_bigrams_determine"):
        assert f"theorem {t}" in src, t
