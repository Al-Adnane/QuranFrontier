"""Test suite for mirror_symmetry_shariah module."""

import pytest
import numpy as np

from research.science.tier3.mirror_symmetry_shariah.mirror_symmetry_shariah import (
    ShariahSymplecticManifold, HaqiqahComplexManifold, MirrorSymmetryFunctor,
    LagrangianRuling, CoherentSheafState, MAQAM_COORDS
)


class TestMirrorSymmetryShariah:
    """Test mirror_symmetry_shariah functionality."""

    def test_shariah_manifold_instantiates(self):
        manifold = ShariahSymplecticManifold(dim=5)
        assert manifold is not None

    def test_haqiqah_manifold_instantiates(self):
        manifold = HaqiqahComplexManifold(dim=5)
        assert manifold is not None

    def test_floer_cohomology_dim_is_non_negative(self):
        manifold = ShariahSymplecticManifold(dim=5)
        L1 = LagrangianRuling(
            "salah", np.array([0.9, 0.7, 0.6, 0.5, 0.4]), "wajib", 0.1, 0
        )
        L2 = LagrangianRuling(
            "zakat", np.array([0.5, 0.6, 0.4, 0.6, 0.9]), "wajib", 0.3, 1
        )
        dim = manifold.floer_cohomology_dim(L1, L2)
        assert isinstance(dim, int)
        assert dim >= 0

    def test_sheaf_to_lagrangian_returns_valid_ruling(self):
        shariah = ShariahSymplecticManifold(dim=5)
        haqiqah = HaqiqahComplexManifold(dim=5)
        functor = MirrorSymmetryFunctor(shariah, haqiqah)
        sheaf = CoherentSheafState(
            state_name="tawbah",
            holomorphic_vector=np.array([1.0, 0.0, 0.0, 0.0, 0.0]),
            chern_character=np.array([1.0, 1.0, 0.5]),
            stability_condition=1.0,
        )
        ruling = functor.sheaf_to_lagrangian(sheaf)
        assert isinstance(ruling, LagrangianRuling)
        assert ruling.deontic_status in ("wajib", "mandub", "mubah", "makruh", "haram")

    def test_ext_groups_has_required_keys(self):
        haqiqah = HaqiqahComplexManifold(dim=5)
        F = CoherentSheafState("tawbah", MAQAM_COORDS["tawbah"], np.array([1.0, 1.0, 0.5]), 1.0)
        G = CoherentSheafState("fana",   MAQAM_COORDS["fana"],   np.array([1.0, 1.0, 0.5]), 2.0)
        result = haqiqah.ext_groups(F, G)
        assert isinstance(result, dict)
        assert "Ext0_dim" in result
        assert "path_exists" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
