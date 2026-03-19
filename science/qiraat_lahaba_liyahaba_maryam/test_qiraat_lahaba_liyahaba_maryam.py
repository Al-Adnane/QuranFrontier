#!/usr/bin/env python3
"""Tests for QiraatLahabaLiyahabaMaryam (QSM-703)."""
import pytest
from science.qiraat_lahaba_liyahaba_maryam.qiraat_lahaba_liyahaba_maryam import QiraatLahabaLiyahabaMaryam


class TestQiraatLahabaLiyahabaMaryam:

    @pytest.fixture
    def model(self):
        return QiraatLahabaLiyahabaMaryam()

    def test_initialization(self, model):
        assert model.model_id == "QSM-703"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "مريم" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("person" in s.lower() or "Person" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) == 3

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"reading": "lahaba", "speaker": "jibreel"})
        for key in ("agent", "intermediary", "speech_act", "directness_score"):
            assert key in result

    def test_lahaba_direct(self, model):
        result = model.compute({"reading": "lahaba", "speaker": "jibreel"})
        assert result["intermediary"] is False
        assert result["directness_score"] == 1.0

    def test_liyahaba_mediated(self, model):
        result = model.compute({"reading": "liyahaba", "speaker": "jibreel"})
        assert result["intermediary"] is True
        assert result["directness_score"] == 0.5

    def test_lahaba_more_direct(self, model):
        r_la = model.compute({"reading": "lahaba"})
        r_li = model.compute({"reading": "liyahaba"})
        assert r_la["directness_score"] > r_li["directness_score"]

    def test_lahaba_agent_is_speaker(self, model):
        result = model.compute({"reading": "lahaba", "speaker": "jibreel"})
        assert result["agent"] == "jibreel"

    def test_liyahaba_agent_is_allah(self, model):
        result = model.compute({"reading": "liyahaba", "speaker": "jibreel"})
        assert result["agent"] == "Allah"

    def test_directness_bounded(self, model):
        r = model.compute({"reading": "lahaba"})
        assert 0.0 < r["directness_score"] <= 1.0

    def test_default_inputs(self, model):
        result = model.compute({})
        assert "speech_act" in result

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4
