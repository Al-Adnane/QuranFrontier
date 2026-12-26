import json
import pathlib
from research.math.suites.frontier import *  # noqa
from research.math.suites.frontier import (strip_membership, fiber_counts_exact, checksum_stars_and_bars,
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
    d = json.loads(pathlib.Path("research/math/suites/mathlab/collatz_attack.json").read_text())
    assert d["verdict_universal"] == "OPEN_NOT_SOLVED"


def test_r3_table_matches():
    p = pathlib.Path("research/math/suites/mathlab/r3_small.json")
    t = json.loads(p.read_text())
    table = dict(t if isinstance(t, list) else t.get("table", t))
    assert verify_r3_table({int(k): v for k, v in table.items()})["verified"]


def test_behrend_is_apfree():
    r = behrend_set(20000, d=6)
    assert r["status"] == "INSTRUMENT_VERIFIED_3AP_FREE"


# ---- the core math: exact image of S and the false log-concavity conjecture ----
def test_image_staircase_equals_bruteforce_fibers():
    """H = {(ell, ell+d) : ell >= c(d)}, c(d) = min coins from E = {a-1} summing to d.
    Checked exhaustively against the exact fibers, so the strip is proved insufficient
    (necessary, not sufficient) rather than merely suspected."""
    from research.cqrf.core.normalizer import ARABIC_ALPHABET_28 as S28
    from research.cqrf.core.abjad import ABJAD_MASHRIQI
    E = sorted({ABJAD_MASHRIQI[c] - 1 for c in S28})
    D = 400
    INF = 10 ** 9
    c = [INF] * (D + 1)
    c[0] = 0
    for e in E:
        for x in range(e, D + 1):
            if c[x - e] + 1 < c[x]:
                c[x] = c[x - e] + 1
    rows = fiber_counts_exact(8)
    for ell in range(1, 9):
        for d in range(0, min(D, 999 * ell) + 1):
            assert (rows[ell].get(ell + d, 0) > 0) == (ell >= c[d]), (ell, d)


def test_top_boundary_gap_is_a_staircase_hole():
    """1900 and 2000 are two-letter sums, 1901..1999 are not: the strip is not the image."""
    from research.cqrf.core.normalizer import ARABIC_ALPHABET_28 as S28
    from research.cqrf.core.abjad import ABJAD_MASHRIQI
    A = sorted(ABJAD_MASHRIQI[c] for c in S28)
    pair = {x + y for x in A for y in A}
    assert 1900 in pair and 2000 in pair
    assert not any(a in pair for a in range(1901, 2000))


def test_log_concavity_conjecture_is_refuted_not_open():
    """C1 is false at the bottom of the support: fiber(2,2)=1, fiber(2,3)=1, fiber(2,4)=2."""
    from research.math.suites.frontier import conjecture_log_concavity
    rows = fiber_counts_exact(8)
    r = conjecture_log_concavity(rows, 2)
    assert r["status"] == "REFUTED"
    assert r["violations"][0] == {"alpha": [2, 3, 4], "fiber": [1, 1, 2]}
    assert rows[2][2] == 1 and rows[2][3] == 1 and rows[2][4] == 2
