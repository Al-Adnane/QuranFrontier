#!/usr/bin/env python3
"""Tests for AlKhaliqCreationOperator (QSM-582)."""
import math
import pytest
from science.al_khaliq_creation_operator.al_khaliq_creation_operator import AlKhaliqCreationOperator


class TestAlKhaliqCreationOperator:

    @pytest.fixture
    def model(self):
        return AlKhaliqCreationOperator()

    def test_initialization(self, model):
        assert model.model_id == "QSM-582"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("a^dagger" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("n_initial", "n_after_creation", "creation_amplitude", "energy_n", "zero_point_energy"):
            assert key in result

    def test_vacuum_creation(self, model):
        result = model.compute({"n": 0})
        assert result["n_after_creation"] == 1

    def test_creation_amplitude_vacuum(self, model):
        result = model.compute({"n": 0})
        assert abs(result["creation_amplitude"] - 1.0) < 1e-9

    def test_creation_amplitude_n3(self, model):
        result = model.compute({"n": 3})
        assert abs(result["creation_amplitude"] - 2.0) < 1e-9

    def test_zero_point_energy(self, model):
        result = model.compute({"n": 0, "omega": 1.0})
        assert abs(result["zero_point_energy"] - 0.5) < 1e-9

    def test_energy_levels_increasing(self, model):
        r0 = model.compute({"n": 0, "omega": 1.0})
        r1 = model.compute({"n": 1, "omega": 1.0})
        assert r1["energy_n"] > r0["energy_n"]

    def test_energy_spacing(self, model):
        r0 = model.compute({"n": 0, "omega": 2.0})
        r1 = model.compute({"n": 1, "omega": 2.0})
        assert abs(r1["energy_n"] - r0["energy_n"] - 2.0) < 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
