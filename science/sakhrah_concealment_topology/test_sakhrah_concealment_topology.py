#!/usr/bin/env python3
"""Tests for SakhrahConcealmentTopology (QSM-568)."""
import pytest
from science.sakhrah_concealment_topology.sakhrah_concealment_topology import SakhrahConcealmentTopology


class TestSakhrahConcealmentTopology:

    @pytest.fixture
    def model(self):
        return SakhrahConcealmentTopology()

    def test_initialization(self, model):
        assert model.model_id == "QSM-568"
        assert model.name is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        r = model.compute({})
        for k in ("pi_1_generators", "is_simply_connected",
                  "euler_characteristic", "concealment_score", "containment_depth"):
            assert k in r

    def test_sphere_simply_connected(self, model):
        r = model.compute({"genus": 0, "n_holes": 0})
        assert r["is_simply_connected"] is True

    def test_sphere_euler_char(self, model):
        r = model.compute({"genus": 0})
        assert r["euler_characteristic"] == 2

    def test_torus_not_simply_connected(self, model):
        r = model.compute({"genus": 1})
        assert r["is_simply_connected"] is False

    def test_concealment_score_sphere(self, model):
        r = model.compute({"genus": 0, "n_holes": 0})
        assert abs(r["concealment_score"] - 1.0) < 1e-9

    def test_concealment_score_decreases_with_holes(self, model):
        r0 = model.compute({"genus": 0, "n_holes": 0})
        r1 = model.compute({"genus": 0, "n_holes": 1})
        assert r1["concealment_score"] < r0["concealment_score"]

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
