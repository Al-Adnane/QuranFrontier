"""Tests for HijriLunarCalendar module."""
import pytest
from science.hijri_lunar_calendar.hijri_lunar_calendar import HijriLunarCalendar


@pytest.fixture
def model():
    return HijriLunarCalendar()


def test_initialization(model):
    assert model.model_id == "QSM-257"
    assert model.name == "Hijri Lunar Calendar"
    assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"
    assert "Quran" in model.islamic_source


def test_mathematical_structures(model):
    structures = model.get_mathematical_structures()
    assert isinstance(structures, list)
    combined = " ".join(structures).lower()
    assert "synodic" in combined or "lunar" in combined


def test_key_equations(model):
    equations = model.get_key_equations()
    assert isinstance(equations, list)
    combined = " ".join(equations)
    assert "29.53" in combined


def test_compute_returns_dict(model):
    result = model.compute({})
    assert isinstance(result, dict)


def test_compute_keys(model):
    result = model.compute({})
    expected_keys = {"julian_day", "lunar_phase", "days_in_month", "is_ramadan",
                     "month_name", "hijri_year", "hijri_score"}
    assert expected_keys.issubset(result.keys())


def test_ramadan_detection(model):
    result = model.compute({"month": 9})
    assert result["is_ramadan"] is True


def test_non_ramadan(model):
    result = model.compute({"month": 1})
    assert result["is_ramadan"] is False


def test_lunar_phase_range(model):
    result = model.compute({})
    assert 0.0 <= result["lunar_phase"] <= 1.0


def test_verify(model):
    v = model.verify()
    assert isinstance(v, dict)
    assert "valid" in v
    assert "checks" in v
    assert "model_id" in v
    assert v["valid"] is True


def test_scholarly_tier(model):
    assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"
