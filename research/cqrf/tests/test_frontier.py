import json
import pathlib
from research.science.mathsuite.frontier import *  # noqa
from research.science.mathsuite.frontier import (strip_membership, fiber_counts_exact, checksum_stars_and_bars,
                            ehrhart_scaling_check, corpus_spectral, vr_persistence,
                            verify_r3_table, behrend_set)


def test_strip_T1():
    assert strip_membership(10, 15)["lower_strip_witness"] == "ب" * 5 + "ا" * 5
    assert not strip_membership(10, 5)["in_strip"]           # alpha < ell impossible
    assert not strip_membership(10, 10001)["in_strip"]       # alpha > 1000*ell impossible


def test_fiber_checksum():
    rows = fiber_counts_exact(12)
    r = checksum_stars_and_bars(rows)
    assert r["verified"], r["violations"]


def test_fiber_lower_strip_nonempty():
    rows = fiber_counts_exact(12)
    for ell in range(1, 13):
        for d in range(ell + 1):
            assert rows[ell].get(ell + d, 0) >= 1


def test_ehrhart_scaling():
    r = ehrhart_scaling_check(t=72.0, ells=range(6, 20))
    assert len(r["ratios"]) >= 4


def test_spectral_uniform_pairs():
    from research.cqrf.core.normalizer import ARABIC_ALPHABET_28 as SIGMA28
    seq = [a + b for a in SIGMA28 for b in SIGMA28]
    r = corpus_spectral(["".join(seq)])
    assert abs(r["entropy_rate_bits"] - r["log2_28"]) < 1e-3   # uniform => max entropy


def test_ph_circle():
    import math as m
    pts = [(10 * m.cos(2 * m.pi * k / 8), 10 * m.sin(2 * m.pi * k / 8)) for k in range(8)]
    d = lambda i, j: ((pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2) ** 0.5
    r = vr_persistence(d, 8)
    assert any(p["death"] == float("inf") or p["death"] - p["birth"] > 5 for p in r["H1"])


def test_ph_clusters():
    pts = [(0, 0), (0.1, 0), (0, 0.1), (100, 100), (100.1, 100), (100, 100.1)]
    d = lambda i, j: ((pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2) ** 0.5
    r = vr_persistence(d, 6)
    assert len([p for p in r["H0"] if p["death"] == float("inf")]) == 1
    assert any(p["death"] != float("inf") and p["death"] > 100 for p in r["H0"])  # inter-cluster merge


def test_guardrail_camelcase_blocked():
    from research.cqrf.core.guardrails import assert_epistemologically_safe, EpistemologicalViolationError
    import pytest
    with pytest.raises(EpistemologicalViolationError):
        assert_epistemologically_safe({"divineIntent": 1, "ok_field": 2})
    assert_epistemologically_safe({"abjadTotal": 5})          # benign camelCase still fine


def test_guardrail_v5_canon_merge():
    """Downloads-scan merge: compact evasions + equality-claim category blocked."""
    from research.cqrf.core.guardrails import assert_epistemologically_safe, EpistemologicalViolationError
    import pytest
    for k in ("miracleProbability", "faithScore", "karamaScore", "hukmDerived",
              "theologicalRank", "s_equals_meaning", "abjadMeans",
              "metricImpliesHukm", "baraka", "kufr_score"):
        with pytest.raises(EpistemologicalViolationError):
            assert_epistemologically_safe({k: 1})
    assert_epistemologically_safe({"abjadTotal": 1, "verse_key": 1, "alpha": 1})


def test_collatz_spec_honest():
    import json
    d = json.loads(pathlib.Path("research/science/mathsuite/mathlab/collatz_attack.json").read_text())
    assert d["verdict_universal"] == "OPEN_NOT_SOLVED"


def test_r3_table_matches():
    p = pathlib.Path("research/science/mathsuite/mathlab/r3_small.json")
    t = json.loads(p.read_text())
    table = dict(t if isinstance(t, list) else t.get("table", t))
    assert verify_r3_table({int(k): v for k, v in table.items()})["verified"]


def test_behrend_is_apfree():
    r = behrend_set(20000, d=6)
    assert r["status"] == "INSTRUMENT_VERIFIED_3AP_FREE"
