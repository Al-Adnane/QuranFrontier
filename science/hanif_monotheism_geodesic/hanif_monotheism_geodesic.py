#!/usr/bin/env python3
"""HanifMonotheismGeodesic: Hanif (pure monotheism) as geodesic path on belief manifold.

Hanif (one who inclines toward pure monotheism) from Quran 2:135 is modelled
geometrically. On the Riemannian manifold of belief states, the path of pure
monotheism (hanifiyya) is the geodesic — the shortest path between any belief
state and the truth. The geodesic equation governs this optimal trajectory.
"""
from typing import Any, Dict, List, Optional
import math


class HanifMonotheismGeodesic:
    """Riemannian geodesic model of hanif (pure monotheism path).

    Islamic sources: Quran 2:135 (Al-Baqarah:135); 3:67 (Al-Imran:67).
    """

    model_id = "QSM-548"
    islamic_source = "Quran 2:135 (Al-Baqarah:135); 3:67 (Al-Imran:67)"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Hanif Monotheism Geodesic"
        self.framework = (
            "Hanif (pure monotheism) as geodesic path on belief manifold - "
            "shortest path to truth; geodesic equation"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Riemannian metric: ds^2 = g_{ij} dx^i dx^j",
            "Geodesic equation: gamma'' + Gamma^i_{jk} gamma'^j gamma'^k = 0",
            "Christoffel symbols: Gamma^i_{jk} = (1/2) g^{il}(d_j g_{kl} + d_k g_{jl} - d_l g_{jk})",
            "Arc length: L = integral(sqrt(g_{ij} x'^i x'^j) dt)",
            "Geodesic uniqueness: unique up to reparametrisation",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "gamma'' + Gamma^i_{jk} gamma'^j gamma'^k = 0 (geodesic equation)",
            "Length functional: L[gamma] = integral sqrt(g(gamma', gamma')) dt",
            "Hanif path minimises L between belief state and truth",
            "Curvature: R^i_{jkl} = d_k Gamma^i_{lj} - d_l Gamma^i_{kj} + ...",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute geodesic arc length on a 2D sphere (belief manifold).

        Parameters
        ----------
        inputs:
            theta1 : float — colatitude of start point (default 0.5).
            phi1   : float — longitude of start point (default 0.0).
            theta2 : float — colatitude of end point (default 1.5).
            phi2   : float — longitude of end point (default 1.0).
            radius : float — manifold radius (default 1.0).

        Returns
        -------
        dict with keys:
            geodesic_length  : great-circle distance on sphere.
            central_angle    : angle in radians between points.
            is_hanif_path    : bool — angle < pi/2 (direct monotheism path).
            path_efficiency  : ratio geodesic / chord length.
            curvature        : Gaussian curvature K = 1/R^2.
        """
        theta1 = float(inputs.get("theta1", 0.5))
        phi1 = float(inputs.get("phi1", 0.0))
        theta2 = float(inputs.get("theta2", 1.5))
        phi2 = float(inputs.get("phi2", 1.0))
        R = float(inputs.get("radius", 1.0))

        if R <= 0:
            R = 1.0

        # Spherical coordinates to Cartesian
        def sph_to_cart(theta: float, phi: float):
            return (
                math.sin(theta) * math.cos(phi),
                math.sin(theta) * math.sin(phi),
                math.cos(theta),
            )

        x1, y1, z1 = sph_to_cart(theta1, phi1)
        x2, y2, z2 = sph_to_cart(theta2, phi2)

        # Central angle (great-circle) via dot product
        dot = x1 * x2 + y1 * y2 + z1 * z2
        dot = max(-1.0, min(1.0, dot))
        central_angle = math.acos(dot)

        geodesic_length = R * central_angle

        # Chord length
        chord = R * math.sqrt(2.0 * (1.0 - dot))
        path_efficiency = geodesic_length / chord if chord > 1e-12 else 1.0

        is_hanif_path = central_angle < math.pi / 2.0
        curvature = 1.0 / (R ** 2)

        return {
            "geodesic_length": geodesic_length,
            "central_angle": central_angle,
            "is_hanif_path": is_hanif_path,
            "path_efficiency": path_efficiency,
            "curvature": curvature,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_same = self.compute({"theta1": 1.0, "phi1": 0.5, "theta2": 1.0, "phi2": 0.5})
        r_antipodal = self.compute({"theta1": 0.0, "phi1": 0.0, "theta2": math.pi, "phi2": 0.0})

        checks.append({
            "name": "same_point_zero_distance",
            "passed": abs(r_same["geodesic_length"]) < 1e-9,
            "detail": "Zero distance between identical points",
        })
        checks.append({
            "name": "antipodal_maximum_distance",
            "passed": abs(r_antipodal["central_angle"] - math.pi) < 1e-6,
            "detail": "Antipodal points: maximum great-circle angle = pi",
        })
        checks.append({
            "name": "curvature_positive",
            "passed": self.compute({})["curvature"] > 0,
            "detail": "Sphere has positive Gaussian curvature",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
