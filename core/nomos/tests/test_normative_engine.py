"""Tests for NormativeEngine deontic solver.

Run with:
    cd /Users/mac/Desktop/QuranFrontier
    python3 -m pytest nomos/tests/test_normative_engine.py -v
"""

import sys
import os

# Ensure project root is on path
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import pytest

from core.nomos.applications.normative_engine import NormativeEngine, NormativeResult, NormEntry


# ── Fixtures ────────────────────────────────────────────────────────────────

@pytest.fixture
def engine():
    """Fresh NormativeEngine instance."""
    return NormativeEngine()


# ── Test 1: NormativeEngine initializes ─────────────────────────────────────

def test_normative_engine_initializes():
    """NormativeEngine() constructs without error."""
    ne = NormativeEngine()
    assert ne is not None


# ── Test 2: add prohibition and query returns PROHIBITED ────────────────────

def test_add_norm_and_query_prohibited(engine):
    """Adding a prohibition and querying returns PROHIBITED."""
    engine.add_norm(
        norm_id="gdpr_biometric",
        deontic_type="prohibited",
        action="collect_biometric_data",
        jurisdiction="EU",
        strength=1.0,
    )
    result = engine.query(action="collect_biometric_data", jurisdiction="EU")
    assert isinstance(result, NormativeResult)
    assert result.status == "PROHIBITED", (
        f"Expected PROHIBITED, got {result.status}"
    )
    assert "gdpr_biometric" in result.triggered_norms


# ── Test 3: UNDETERMINED when no norms match ────────────────────────────────

def test_undetermined_when_no_norms_match(engine):
    """Query for an action with no registered norms returns UNDETERMINED."""
    result = engine.query(action="teleport_to_mars", jurisdiction="general")
    assert result.status == "UNDETERMINED"
    assert result.confidence == 0.0
    assert result.triggered_norms == []


# ── Test 4: conflict detection (wajib + haram on same action) ───────────────

def test_conflict_detection(engine):
    """Registering obligatory + prohibited on same action → conflict detected."""
    engine.add_norm(
        norm_id="prayer_obligation",
        deontic_type="obligatory",
        action="friday_prayer",
        jurisdiction="general",
        strength=1.0,
    )
    engine.add_norm(
        norm_id="prayer_ban",
        deontic_type="prohibited",
        action="friday_prayer",
        jurisdiction="general",
        strength=1.0,
    )
    conflicts = engine.detect_conflicts()
    assert len(conflicts) >= 1, "Expected at least one conflict"
    norm_ids_in_conflicts = set()
    for c in conflicts:
        norm_ids_in_conflicts.add(c["norm_a"])
        norm_ids_in_conflicts.add(c["norm_b"])
    assert "prayer_obligation" in norm_ids_in_conflicts or "prayer_ban" in norm_ids_in_conflicts


# ── Test 5: resolve_conflict temporal — later norm wins ─────────────────────

def test_resolve_conflict_temporal(engine):
    """With temporal strategy, the later-registered norm wins."""
    engine.add_norm(
        norm_id="old_rule",
        deontic_type="permitted",
        action="data_sharing",
        jurisdiction="general",
        strength=0.5,
    )
    engine.add_norm(
        norm_id="new_rule",
        deontic_type="prohibited",
        action="data_sharing",
        jurisdiction="general",
        strength=1.0,
    )
    winner = engine.resolve_conflict("old_rule", "new_rule", strategy="temporal")
    assert winner == "new_rule", (
        f"Expected 'new_rule' to win with temporal strategy, got '{winner}'"
    )


# ── Test 6: multiple jurisdictions are independent ──────────────────────────

def test_multiple_jurisdictions_independent(engine):
    """EU prohibition does not affect a US query."""
    engine.add_norm(
        norm_id="eu_ban",
        deontic_type="prohibited",
        action="facial_recognition",
        jurisdiction="EU",
        strength=1.0,
    )
    engine.add_norm(
        norm_id="us_permit",
        deontic_type="permitted",
        action="facial_recognition",
        jurisdiction="US",
        strength=0.5,
    )
    eu_result = engine.query(action="facial_recognition", jurisdiction="EU")
    us_result = engine.query(action="facial_recognition", jurisdiction="US")

    assert eu_result.status == "PROHIBITED", (
        f"Expected EU to be PROHIBITED, got {eu_result.status}"
    )
    assert us_result.status == "PERMITTED", (
        f"Expected US to be PERMITTED, got {us_result.status}"
    )


# ── Test 7: reset() clears all norms ────────────────────────────────────────

def test_reset_clears_norms(engine):
    """reset() leaves norms list empty."""
    engine.add_norm(
        norm_id="some_norm",
        deontic_type="prohibited",
        action="something",
        jurisdiction="general",
    )
    assert len(engine.get_norms()) == 1

    engine.reset()
    assert len(engine.get_norms()) == 0

    # Query after reset → UNDETERMINED
    result = engine.query(action="something", jurisdiction="general")
    assert result.status == "UNDETERMINED"
