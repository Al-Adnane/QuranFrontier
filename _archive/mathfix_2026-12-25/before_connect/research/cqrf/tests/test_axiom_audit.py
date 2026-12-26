"""The axiom gate: compiling is not proving.

A Lean file elaborates with `sorry` (admitting `sorryAx`), with a declared `axiom`,
and with `native_decide` (trusting the compiled evaluator via `Lean.ofReduceBool`).
Only `#print axioms` distinguishes those from a kernel proof, so the gate is a
whitelist over the reported axiom set — an unknown constant fails rather than passes.
"""
from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from research.math.formal.axiom_audit import (
    STD_AXIOMS,
    audit_all,
    classify,
    summarise,
)

_FORMAL = Path(__file__).resolve().parents[2] / "math" / "formal"


def _lean() -> str:
    found = shutil.which("lean")
    if found:
        return found
    cand = Path.home() / ".elan" / "bin" / "lean"
    return str(cand) if cand.exists() else ""


def test_classify_standard_axioms_are_safe():
    assert classify([]) == "KERNEL_SAFE"
    assert classify(sorted(STD_AXIOMS)) == "KERNEL_SAFE"
    assert classify(["propext"]) == "KERNEL_SAFE"


def test_classify_sorry_is_a_failure():
    assert classify(["sorryAx"]) == "SORRY"
    assert classify(["propext", "sorryAx"]) == "SORRY"


def test_classify_native_decide_is_flagged_not_forgiven():
    assert classify(["Lean.ofReduceBool", "Lean.trustCompiler"]) == "TRUSTED_NATIVE"


def test_classify_unknown_axiom_fails_closed():
    """A local axiom — `axiom riemann : ...` — must not pass as safe."""
    assert classify(["myLocalAxiom"]) == "UNEXPECTED"
    assert classify(["propext", "everything"]) == "UNEXPECTED"


def test_audit_script_has_no_sorry_shortcut():
    src = (_FORMAL / "axiom_audit.py").read_text(encoding="utf-8")
    assert "sorry" in src  # it is named, so the classifier cannot silently ignore it
    assert "#print axioms" in src


def test_toolchain_is_pinned():
    """The RH replay pins its image and Mathlib commit; we pin the Lean build.

    Without `lean-toolchain`, elan resolves the machine default, so the same source
    can be checked by a different kernel on a different day — measured here on
    2026-11-20: 4.34.1 inside the repo, 4.36.0 in /tmp.
    """
    from research.math.formal.axiom_audit import pinned_toolchain

    pin = pinned_toolchain()
    assert pin is not None, "the repo must pin its Lean toolchain"
    assert pin.read_text(encoding="utf-8").strip().startswith("leanprover/lean4:")


def test_no_sorry_or_local_axioms_in_sources():
    import re

    for path in sorted(_FORMAL.glob("*.lean")):
        src = path.read_text(encoding="utf-8")
        src = re.sub(r"/-.*?-/", "", src, flags=re.S)
        src = re.sub(r"--[^\n]*", "", src)
        assert "sorry" not in src, f"{path.name} uses sorry"
        assert not re.search(r"^\s*axiom\s+\w", src, re.M), f"{path.name} declares an axiom"


@pytest.mark.skipif(not _lean(), reason="no Lean toolchain installed")
def test_every_declaration_rests_only_on_standard_axioms():
    """The whole layer, audited: no SORRY, no broken file, no unaccounted constant."""
    verdicts = audit_all()
    assert verdicts, "no theorems found in the formal layer"
    counts = summarise(verdicts)
    assert counts["SORRY"] == 0
    assert counts["DOES_NOT_COMPILE"] == 0
    assert counts["UNEXPECTED"] == 0
    assert counts["KERNEL_SAFE"] == len(verdicts), [
        (v.file, v.name, v.axioms) for v in verdicts if not v.ok
    ]
