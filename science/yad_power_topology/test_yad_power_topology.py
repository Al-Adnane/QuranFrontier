#!/usr/bin/env python3
"""Tests for YadPowerTopology (QSM-553)."""
import pytest
from science.yad_power_topology.yad_power_topology import YadPowerTopology


class TestYadPowerTopology:

    @pytest.fixture
    def model(self):
        return YadPowerTopology()

    def test_initialization(self, model):
        assert model.model_id == "QSM-553"
        assert model.name is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("cover" in s.lower() for s in structs)

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        r = model.compute({"n_sheets": 3})
        for k in ("n_sheets", "deck_group_order", "monodromy_action",
                  "path_lift_length", "is_universal_cover"):
            assert k in r

    def test_fibre_size(self, model):
        r = model.compute({"n_sheets": 5})
        assert r["n_sheets"] == 5

    def test_deck_group_order(self, model):
        r = model.compute({"n_sheets": 4})
        assert r["deck_group_order"] == 4

    def test_monodromy_is_permutation(self, model):
        r = model.compute({"n_sheets": 4})
        assert sorted(r["monodromy_action"]) == list(range(4))

    def test_universal_cover_single_sheet(self, model):
        r = model.compute({"n_sheets": 1})
        assert r["is_universal_cover"] is True

    def test_path_lift_length(self, model):
        r = model.compute({"path_length": 2.5})
        assert abs(r["path_lift_length"] - 2.5) < 1e-9

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
