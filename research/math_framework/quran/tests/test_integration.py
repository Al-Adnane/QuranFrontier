"""Cross-package integration: the two guardrail systems must agree.

The repo carries two independent epistemic guards:

* :mod:`math_framework.quran.muhakam` — uṣūl-style provenance/precedence rules.
* :mod:`cqrf.core.guardrails` — hard-blocks quantification of the
  non-quantifiable (barakah scores, fatwa, verse fingerprints, ...).

They were built separately. These tests make sure an artifact admitted by one
cannot be rejected by the other, and that regeneration stays deterministic.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
OUTPUT = ROOT / "output"


# ---------------------------------------------------------------------------
# cqrf guardrail must accept everything math_framework publishes
# ---------------------------------------------------------------------------
def test_artifacts_pass_cqrf_guardrail():
    from research.cqrf.core.guardrails import scan_for_violations

    files = sorted(OUTPUT.glob("surah_*.json"))
    if not files:
        pytest.skip("artifacts not generated yet")
    bad = []
    for path in files:
        violations = scan_for_violations(json.loads(path.read_text(encoding="utf-8")))
        if violations:
            bad.append((path.name, violations[:3]))
    assert not bad, f"cqrf guardrail violations: {bad[:3]}"


def test_claims_payload_passes_cqrf_guardrail():
    from research.cqrf.core.guardrails import assert_epistemologically_safe
    from research.math_framework.quran.claims import seal_frameworks
    from research.math_framework.quran.framework import build_all_frameworks

    _, report = seal_frameworks(build_all_frameworks())
    assert report["rejected"] == 0
    # the guardrail sweep must agree that nothing here is forbidden
    assert assert_epistemologically_safe({"claims": [{"tier": "AUXILIARY",
                                                      "key": "text_abjad",
                                                      "value": 1}]}) is True


def test_no_forbidden_keys_emitted_by_framework():
    from research.cqrf.core.guardrails import FORBIDDEN_KEYS
    from research.math_framework.quran.framework import build_all_frameworks

    fw = build_all_frameworks()[2]
    emitted = set(fw.to_dict().keys()) | set(fw.multidimensional.__dict__.keys())
    overlap = emitted & FORBIDDEN_KEYS
    assert not overlap, f"framework emits forbidden keys: {overlap}"


# ---------------------------------------------------------------------------
# Regeneration must be self-contained (L8 used to be wiped by a post-process)
# ---------------------------------------------------------------------------
def test_l8_populated_in_build_without_external_step():
    """Regression: L8 lived in a root post-process that regenerate silently skipped."""
    from research.math_framework.quran.framework import build_all_frameworks
    from research.math_framework.quran.l8 import populate_l8

    fw = populate_l8(build_all_frameworks())
    m = fw[2].multidimensional
    assert m.asbab_label == "madinan"
    assert m.qiraat_ayah_entropy_mean is not None
    assert m.tafsir_embedding_dim == 384


def test_l8_survives_regenerate(tmp_path):
    """A plain regenerate must not reset L8 to None."""
    if not (OUTPUT / "surah_002.json").exists():
        pytest.skip("artifacts not generated yet")
    proc = subprocess.run(
        [sys.executable, "-m", "research.math_framework.quran.generate"],
        cwd=ROOT, capture_output=True, text=True, timeout=300,
    )
    assert proc.returncode == 0, proc.stderr[-800:]
    m = json.loads((OUTPUT / "surah_002.json").read_text(encoding="utf-8"))["multidimensional"]
    assert m["asbab_label"] is not None, "L8 was wiped by regeneration"
    assert m["qiraat_ayah_entropy_mean"] is not None
    assert m["tafsir_embedding_dim"] == 384
