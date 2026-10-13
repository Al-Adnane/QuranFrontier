"""Tests for EthicsCore multi-tradition reasoning engine.

Run with:
    cd /Users/mac/Desktop/QuranFrontier
    python3 -m pytest nomos/tests/test_ethics_core.py -v
"""

import sys
import os

# Ensure project root is on path
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import pytest

from core.nomos.applications.ethics_core import EthicsCore, EthicsReport, TraditionAnalysis


# ── Fixtures ────────────────────────────────────────────────────────────────

@pytest.fixture
def core():
    """Fresh EthicsCore instance."""
    return EthicsCore()


# ── Test 1: EthicsCore initializes without error ────────────────────────────

def test_ethics_core_initializes():
    """EthicsCore() constructs without raising."""
    ec = EthicsCore()
    assert ec is not None


# ── Test 2: analyze() returns EthicsReport ──────────────────────────────────

def test_analyze_returns_ethics_report(core):
    """analyze() returns an EthicsReport instance."""
    result = core.analyze({"subject": "trade", "description": "fair exchange"})
    assert isinstance(result, EthicsReport)


# ── Test 3: riba shows at least Islamic rejection ───────────────────────────

def test_riba_is_contested_or_rejected(core):
    """Riba analysis: consensus is CONTESTED or REJECTED; Islamic tradition rejects it."""
    result = core.analyze({
        "subject": "riba",
        "description": "charging interest on a loan",
    })
    assert result.consensus in ("CONTESTED", "REJECTED"), (
        f"Expected CONTESTED or REJECTED, got {result.consensus}"
    )
    # Islamic tradition must reject riba
    if "islamic" in result.per_tradition:
        assert not result.per_tradition["islamic"].approves, (
            "Islamic tradition should reject riba"
        )


# ── Test 4: fair trade with beneficiaries=10, harmed=0 gets APPROVED ────────

def test_fair_trade_approved(core):
    """Fair trade with many beneficiaries and no harmed parties → APPROVED."""
    result = core.analyze({
        "subject": "trade",
        "description": "fair trade of goods",
        "beneficiaries": 10,
        "harmed_parties": 0,
        "intensity": 1.0,
        "certainty": 0.9,
        "reversible": True,
    })
    assert result.consensus == "APPROVED", (
        f"Expected APPROVED for fair trade, got {result.consensus}. "
        f"Per-tradition: {[(t, a.score) for t, a in result.per_tradition.items()]}"
    )


# ── Test 5: moral_uncertainty in [0, 1] ─────────────────────────────────────

def test_moral_uncertainty_in_range(core):
    """moral_uncertainty is always within [0.0, 1.0]."""
    for action in [
        {"subject": "riba"},
        {"subject": "trade", "beneficiaries": 5},
        {"subject": "lying"},
        {"subject": "charity"},
    ]:
        result = core.analyze(action)
        assert 0.0 <= result.moral_uncertainty <= 1.0, (
            f"moral_uncertainty={result.moral_uncertainty} out of range for {action}"
        )


# ── Test 6: get_traditions() returns >= 4 traditions ────────────────────────

def test_get_traditions(core):
    """get_traditions() returns at least 4 tradition names."""
    traditions = core.get_traditions()
    assert len(traditions) >= 4, (
        f"Expected >= 4 traditions, got {len(traditions)}: {traditions}"
    )


# ── Test 7: per_tradition scores all in [0, 1] ──────────────────────────────

def test_per_tradition_scores_in_range(core):
    """All per-tradition scores are within [0.0, 1.0]."""
    result = core.analyze({
        "subject": "fraud",
        "description": "deceiving customers for profit",
    })
    for tradition, analysis in result.per_tradition.items():
        assert 0.0 <= analysis.score <= 1.0, (
            f"Score for {tradition} is {analysis.score}, out of [0, 1]"
        )
        assert isinstance(analysis, TraditionAnalysis)
        assert analysis.tradition == tradition
