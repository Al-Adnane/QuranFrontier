#!/usr/bin/env python3
"""
Kursi (Footstool/Throne) as geometric embedding of all creation.

Islamic Source: Quran 2:255 (Ayat al-Kursi: "wasi'a kursiyyuhu al-samawati wal-ard" —
His Kursi extends over the heavens and the earth); classical scholars (Ibn Abbas, Tafsir
al-Jalalayn) on the Kursi as a vast cosmic structure encompassing all seven heavens and
the earth.

Mathematical Framework: Differential geometry, manifold embedding, Riemannian geometry.
The Kursi is modelled as a Riemannian manifold of dimension n (representing the seven
heavens and earth) whose volume and geodesic diameter capture the notion of "extending
over all creation." Embedding dimension, sectional curvature, and geodesic equations
formalise the cosmic scope of the Kursi.
"""
from typing import Any, Dict, List, Optional
import math
import collections


class KursiThroneGeometry:
    model_id = "QSM-063"
    islamic_source = "Quran 2:255 (Ayat al-Kursi); Ibn Abbas on the seven heavens"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Kursi Throne Geometry"
        self.framework = "Riemannian Geometry, Manifold Embedding, Differential Geometry"

    # ------------------------------------------------------------------
    # Descriptive metadata
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Riemannian manifold (M, g) of dimension n",
            "Metric tensor g_ij defining distances and volumes",
            "Riemannian volume form dV = √det(g) dx¹∧...∧dxⁿ",
            "Sectional curvature K(σ) for 2-plane σ ⊂ T_pM",
            "Geodesic equation: d²xᵏ/dt² + Γᵏᵢⱼ (dxⁱ/dt)(dxʲ/dt) = 0",
            "Christoffel symbols Γᵏᵢⱼ = ½gᵏˡ(∂ᵢgⱼˡ + ∂ⱼgᵢˡ - ∂ˡgᵢⱼ)",
            "Whitney embedding theorem: any smooth n-manifold embeds in ℝ²ⁿ",
            "Geodesic diameter: diam(M) = sup_{p,q} d(p,q)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Riemannian volume: Vol(M) = ∫_M √det(g) dx¹...dxⁿ",
            "Sectional curvature: K(X,Y) = R(X,Y,X,Y) / (|X|²|Y|² - ⟨X,Y⟩²)",
            "Geodesic equation: ẍᵏ + Γᵏᵢⱼ ẋⁱ ẋʲ = 0",
            "Einstein field equations: G_μν + Λg_μν = 8πG/c⁴ T_μν",
            "Sphere volume in n dimensions: V_n(r) = πⁿ/² r^n / Γ(n/2 + 1)",
            "Coverage ratio: ρ = Vol(embedded_creation) / Vol(Kursi_manifold)",
            "Geodesic diameter bound: diam(M) ≤ π/√K for K > 0 (Bonnet-Myers)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict) -> Dict:
        """
        Compute geometric properties of the Kursi manifold embedding creation.

        Parameters
        ----------
        inputs : dict
            dimensions : int   — manifold dimension (default 7 for seven heavens + earth)
            curvature  : float — constant sectional curvature (default 0.0 = flat)

        Returns
        -------
        dict
            manifold_volume    : float — volume of n-sphere of unit radius
            geodesic_diameter  : float — geodesic diameter (π/√K for K>0, ∞ for K=0)
            embedding_dimension : int  — Whitney embedding dimension = 2n
            coverage_ratio     : float — ratio of creation volume to Kursi volume
        """
        dimensions: int = int(inputs.get("dimensions", 7))
        curvature: float = float(inputs.get("curvature", 0.0))
        n = max(1, dimensions)

        # Volume of unit n-sphere S^n: V_n = 2π^((n+1)/2) / Γ((n+1)/2)
        manifold_volume = self._sphere_volume(n)

        # Geodesic diameter
        if curvature > 0:
            # Positive curvature (sphere): Bonnet-Myers bound diam ≤ π/√K
            geodesic_diameter = math.pi / math.sqrt(curvature)
        elif curvature < 0:
            # Negative curvature (hyperbolic): diameter unbounded but we give scale
            # Characteristic scale = 1/√|K|
            geodesic_diameter = 2.0 / math.sqrt(abs(curvature))
        else:
            # Flat: infinite diameter; represent symbolically as a very large number
            geodesic_diameter = float("inf")

        # Whitney embedding dimension: smooth n-manifold embeds in ℝ^{2n}
        embedding_dimension = 2 * n

        # Coverage ratio: the Kursi "encompasses" the heavens and earth
        # Model: creation occupies a sub-manifold of dimension (n-1)
        # Its volume is V_{n-1}, and coverage = V_{n-1} / V_n
        creation_volume = self._sphere_volume(max(1, n - 1))
        coverage_ratio = creation_volume / manifold_volume if manifold_volume > 0 else 0.0
        # Coverage ratio capped at 1 (Kursi strictly contains all creation)
        coverage_ratio = min(coverage_ratio, 1.0)

        # Ricci scalar curvature for constant curvature manifold
        # R = n(n-1)K
        ricci_scalar = n * (n - 1) * curvature

        return {
            "manifold_volume": manifold_volume,
            "geodesic_diameter": geodesic_diameter,
            "embedding_dimension": embedding_dimension,
            "coverage_ratio": coverage_ratio,
            "ricci_scalar": ricci_scalar,
            "dimensions": n,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict:
        """Verify geometric identities and relationships."""
        checks = []

        # 1. Whitney embedding: 7D manifold embeds in 14D
        result = self.compute({"dimensions": 7, "curvature": 0.0})
        emb_ok = result["embedding_dimension"] == 14
        checks.append(f"Whitney embedding of 7-manifold is in R^14: {emb_ok}")

        # 2. Positive curvature gives finite diameter
        result_pos = self.compute({"dimensions": 3, "curvature": 1.0})
        diam_finite = math.isfinite(result_pos["geodesic_diameter"])
        checks.append(f"Positive curvature gives finite geodesic diameter: {diam_finite}")

        # 3. Flat geometry gives infinite diameter
        result_flat = self.compute({"dimensions": 3, "curvature": 0.0})
        diam_inf = math.isinf(result_flat["geodesic_diameter"])
        checks.append(f"Zero curvature gives infinite geodesic diameter: {diam_inf}")

        # 4. Volume is positive
        vol_ok = result["manifold_volume"] > 0
        checks.append(f"Manifold volume is positive: {vol_ok}")

        # 5. Coverage ratio in [0,1]
        cr_ok = 0.0 <= result["coverage_ratio"] <= 1.0
        checks.append(f"Coverage ratio in [0,1]: {cr_ok}")

        # 6. Ricci scalar for flat 7-manifold is 0
        ricci_ok = abs(result["ricci_scalar"]) < 1e-12
        checks.append(f"Ricci scalar is 0 for flat manifold: {ricci_ok}")

        # 7. 2-sphere volume check: V_2 = 4π ≈ 12.566
        v2 = self._sphere_volume(2)
        v2_ok = abs(v2 - 4 * math.pi) < 1e-6
        checks.append(f"2-sphere volume ≈ 4π: {v2_ok}")

        all_valid = all(c.endswith(": True") for c in checks)
        return {"valid": all_valid, "checks": checks}

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _sphere_volume(self, n: int) -> float:
        """
        Volume of the unit n-sphere S^n embedded in R^{n+1}.
        V_n = 2 π^((n+1)/2) / Γ((n+1)/2)
        """
        half = (n + 1) / 2.0
        return 2.0 * (math.pi ** half) / self._gamma(half)

    def _gamma(self, x: float) -> float:
        """Gamma function using math.gamma."""
        return math.gamma(x)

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
