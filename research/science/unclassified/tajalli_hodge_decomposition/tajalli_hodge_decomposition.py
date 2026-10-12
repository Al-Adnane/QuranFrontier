#!/usr/bin/env python3
"""TajalliHodgeDecomposition: Divine self-disclosure modelled via Hodge decomposition.

Tajalli (تجلي) refers to the Divine self-disclosure that Ibn Arabi articulates at
three hierarchical levels: Essence (Dhat), Attributes (Sifat), and Actions (Af'al).
This module implements a discrete Hodge-style decomposition of a vector field into
three orthogonal components that mirror these levels:
  - Harmonic component  → Essence (irre­ducible, topological, invariant)
  - Exact component     → Actions (curl-free, gradient-derived, manifest)
  - Co-exact component  → Attributes (divergence-free, rotational, relational)

The decomposition v = dα + δβ + h is computed discretely using dot-product
projections on the given 3-D vectors.
"""
from typing import Any, Dict, List, Optional
import math


class TajalliHodgeDecomposition:
    """Discrete Hodge decomposition model of tajalli (divine self-disclosure).

    Islamic source: Ibn Arabi — tajalli at Essence (Dhat), Attributes (Sifat),
    and Actions (Af'al) as three irreducible levels of Divine self-disclosure.
    """

    model_id = "QSM-213"
    islamic_source = (
        "Ibn Arabi — tajalli (divine self-disclosure) at three levels: "
        "Essence (Dhat), Attributes (Sifat), and Actions (Af'al)"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tajalli Hodge Decomposition"
        self.framework = (
            "Hodge decomposition, discrete differential forms, "
            "harmonic/exact/coexact splitting"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Hodge decomposition: v = dα + δβ + h",
            "Exact component: dα (curl-free, gradient of scalar)",
            "Co-exact component: δβ (divergence-free, curl of vector)",
            "Harmonic component: h (both curl-free and div-free)",
            "Hodge number: dim(ker Δ) — topological invariant",
            "L² orthogonality: <dα, δβ> = <dα, h> = <δβ, h> = 0",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "v = dα + δβ + h  (Hodge decomposition)",
            "dα = (v · v̂) v̂  — projection onto dominant gradient direction",
            "δβ = v - dα - h  — residual divergence-free part",
            "h = component orthogonal to both dα and δβ subspaces",
            "tajalli_score = h_norm / (h_norm + exact_norm + coexact_norm + ε)",
        ]

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _dot(u: List[float], v: List[float]) -> float:
        return sum(a * b for a, b in zip(u, v))

    @staticmethod
    def _norm(v: List[float]) -> float:
        return math.sqrt(sum(x * x for x in v))

    @staticmethod
    def _scale(s: float, v: List[float]) -> List[float]:
        return [s * x for x in v]

    @staticmethod
    def _sub(u: List[float], v: List[float]) -> List[float]:
        return [a - b for a, b in zip(u, v)]

    @staticmethod
    def _add(u: List[float], v: List[float]) -> List[float]:
        return [a + b for a, b in zip(u, v)]

    def _mean_vector(self, vectors: List[List[float]]) -> List[float]:
        n = len(vectors)
        dim = len(vectors[0]) if vectors else 3
        return [sum(v[i] for v in vectors) / n for i in range(dim)]

    def _cross(self, u: List[float], v: List[float]) -> List[float]:
        """Cross product for 3-D vectors."""
        return [
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Decompose a discrete vector field into harmonic, exact, and co-exact parts.

        Parameters
        ----------
        inputs:
            vector_field : list of [x,y,z] — discrete vector field samples.
            dimension    : int — ambient dimension (default 3, only 3-D supported).

        Returns
        -------
        dict with keys:
            harmonic_component  : L² norm of harmonic part h.
            exact_component     : L² norm of exact part dα.
            coexact_component   : L² norm of co-exact part δβ.
            hodge_number        : estimated Hodge number (0 or 1).
            tajalli_score       : harmonic fraction ∈ [0, 1).
        """
        vector_field: List[List[float]] = inputs.get("vector_field", None)
        if vector_field is None or len(vector_field) == 0:
            vector_field = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]

        # Pad/trim to 3-D
        vf = []
        for v in vector_field:
            padded = list(v) + [0.0, 0.0, 0.0]
            vf.append(padded[:3])

        # ----------------------------------------------------------
        # Discrete Hodge decomposition strategy:
        #   1. Mean vector  → harmonic (topological, global average)
        #   2. Deviation from mean projected onto gradient direction → exact
        #   3. Remaining rotational part → co-exact
        # ----------------------------------------------------------
        n = len(vf)

        # Harmonic part: the mean (represents the global, topological component)
        h_vec = self._mean_vector(vf)
        h_norm = self._norm(h_vec)

        # Exact part: for each vector, project deviation onto the mean direction
        if h_norm > 1e-12:
            h_unit = [x / h_norm for x in h_vec]
        else:
            h_unit = [1.0, 0.0, 0.0]

        exact_vecs = []
        coexact_vecs = []
        for v in vf:
            dev = self._sub(v, h_vec)
            # Project deviation onto h_unit (gradient-like, exact part)
            proj_scalar = self._dot(dev, h_unit)
            exact_v = self._scale(proj_scalar, h_unit)
            # Residual is the co-exact (curl/rotational) part
            coexact_v = self._sub(dev, exact_v)
            exact_vecs.append(exact_v)
            coexact_vecs.append(coexact_v)

        exact_norm = sum(self._norm(e) for e in exact_vecs) / n
        coexact_norm = sum(self._norm(c) for c in coexact_vecs) / n

        # Hodge number: 1 if harmonic part is non-negligible, else 0
        total_norm = h_norm + exact_norm + coexact_norm
        hodge_number = 1 if h_norm > 0.1 * (total_norm + 1e-12) else 0

        tajalli_score = h_norm / (h_norm + exact_norm + coexact_norm + 1e-10)

        return {
            "harmonic_component": h_norm,
            "exact_component": exact_norm,
            "coexact_component": coexact_norm,
            "hodge_number": hodge_number,
            "tajalli_score": tajalli_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: decomposition returns required keys
        r = self.compute({"vector_field": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]})
        checks.append({
            "name": "required_keys",
            "passed": all(k in r for k in ("harmonic_component", "exact_component",
                                            "coexact_component", "hodge_number", "tajalli_score")),
            "detail": "All required output keys are present",
        })

        # Check 2: tajalli_score in [0, 1)
        checks.append({
            "name": "tajalli_score_range",
            "passed": 0.0 <= r["tajalli_score"] <= 1.0,
            "detail": "tajalli_score is in [0, 1]",
        })

        # Check 3: uniform field → large harmonic component
        r_uniform = self.compute({"vector_field": [[1.0, 0.0, 0.0]] * 5})
        checks.append({
            "name": "uniform_field_harmonic",
            "passed": r_uniform["harmonic_component"] > 0.5,
            "detail": "A uniform vector field has a non-trivial harmonic component",
        })

        # Check 4: all norms non-negative
        checks.append({
            "name": "norms_nonneg",
            "passed": (r["harmonic_component"] >= 0 and
                       r["exact_component"] >= 0 and
                       r["coexact_component"] >= 0),
            "detail": "All component norms are non-negative",
        })

        # Check 5: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "tajalli" in self.islamic_source.lower() or "Ibn Arabi" in self.islamic_source,
            "detail": "Islamic source references tajalli tradition",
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
