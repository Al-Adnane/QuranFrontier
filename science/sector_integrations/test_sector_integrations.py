#!/usr/bin/env python3
"""Test suite for sector_integrations module."""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
import pytest
from science.sector_integrations.sector_integrations import SectorIntegrations


class TestSectorIntegrations:
    @pytest.fixture
    def model(self):
        return SectorIntegrations()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "n_sectors" in result
        assert "n_modules" in result
        assert "integration_density" in result

    def test_sector_map_nonempty(self, model):
        assert len(model.sector_map) > 0

    def test_get_modules_for_sector(self, model):
        mods = model.get_modules_for_sector("economics")
        assert isinstance(mods, list)
        assert len(mods) > 0
        assert "zakat_hydrodynamics" in mods

    def test_get_sectors_for_module(self, model):
        sectors = model.get_sectors_for_module("zakat_hydrodynamics")
        assert isinstance(sectors, list)
        assert "economics" in sectors

    def test_module_centrality_bounded(self, model):
        c = model.module_centrality("zakat_hydrodynamics")
        assert 0.0 <= c <= 1.0

    def test_sector_overlap_bounded(self, model):
        overlap = model.sector_overlap("economics", "social")
        assert 0.0 <= overlap <= 1.0

    def test_query_sector_in_compute(self, model):
        result = model.compute({"query_sector": "physics"})
        assert "sector_modules" in result
        assert isinstance(result["sector_modules"], list)

    def test_query_module_in_compute(self, model):
        result = model.compute({"query_module": "zakat_hydrodynamics"})
        assert "module_sectors" in result
        assert "module_centrality" in result

    def test_active_modules_coverage(self, model):
        result = model.compute({"active_modules": ["zakat_hydrodynamics"]})
        assert "sector_coverage" in result
        assert result["sector_coverage"]["economics"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert isinstance(result["checks"], list)

    def test_islamic_grounding(self, model):
        assert model.islamic_source is not None
        assert len(model.islamic_source) > 10

    def test_all_modules_list(self, model):
        all_mods = model.get_all_modules()
        assert len(all_mods) > 0
        assert len(all_mods) == len(set(all_mods))  # no duplicates
