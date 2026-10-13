"""Test suite for information_geometry_iman module."""

import pytest
import numpy as np

from research.science.aqidah.information_geometry_iman.information_geometry_iman import (
    ImanExponentialFamily, FisherRaoManifold, ImanGeodesics, N_PILLARS
)


class TestInformationGeometryIman:
    """Test information_geometry_iman functionality."""

    def test_iman_exponential_family_instantiates(self):
        family = ImanExponentialFamily()
        assert family is not None
        assert family.n == N_PILLARS

    def test_mean_parameters_are_in_unit_interval(self):
        family = ImanExponentialFamily()
        theta = np.zeros(N_PILLARS)
        mu = family.mean_parameters(theta)
        assert mu.shape == (N_PILLARS,)
        assert np.all(mu >= 0.0)
        assert np.all(mu <= 1.0)

    def test_belief_manifold_analysis_returns_dict(self):
        family = ImanExponentialFamily()
        manifold = FisherRaoManifold(family)
        theta = np.array([4.0, 3.5, 3.0, 2.5, 3.0, 2.0])
        result = manifold.belief_manifold_analysis(theta)
        assert isinstance(result, dict)
        assert len(result) > 0

    def test_belief_analysis_has_expected_keys(self):
        family = ImanExponentialFamily()
        manifold = FisherRaoManifold(family)
        theta = np.array([4.0, 3.5, 3.0, 2.5, 3.0, 2.0])
        result = manifold.belief_manifold_analysis(theta)
        assert any(k in result for k in ["belief_state", "belief_entropy", "total_faith_intensity"])

    def test_kl_divergence_is_non_negative(self):
        family = ImanExponentialFamily()
        theta1 = np.array([1.0, 1.0, 1.0, 1.0, 1.0, 1.0])
        theta2 = np.array([4.0, 4.0, 4.0, 4.0, 4.0, 4.0])
        kl = family.kl_divergence(theta1, theta2)
        assert kl >= 0.0

    def test_geodesic_convert_path_returns_dict(self):
        family = ImanExponentialFamily()
        manifold = FisherRaoManifold(family)
        geodesics = ImanGeodesics(manifold)
        result = geodesics.convert_path("agnostic", "practicing_muslim")
        assert isinstance(result, dict)
        assert result["path_length"] > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
