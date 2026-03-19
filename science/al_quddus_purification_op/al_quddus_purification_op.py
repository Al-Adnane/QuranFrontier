#!/usr/bin/env python3
"""AlQuddusPurificationOp: Orthogonal projection as purification operator.

Quran 59:23 — Al-Quddus, The Holy/Pure. Holiness is modelled as orthogonal
projection onto a pure subspace: P_S(v) = sum_i <v, e_i> e_i. The purity
ratio measures how much of the vector lies in the pure subspace.
"""
import math
from typing import Any, Dict, List, Optional


class AlQuddusPurificationOp:
    """Projection operator as purification model grounded in Quran 59:23.

    Islamic source: Quran 59:23 — 'Al-Quddus — The Holy/Pure.'
    """

    model_id = "QSM-423"
    islamic_source = "Quran 59:23 — 'Al-Quddus — The Holy/Pure'"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Quddus Purification Operator"
        self.framework = "Projection operator, purification via orthogonal projection"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Orthogonal projection: P_S(v) = sum_i <v, e_i> * e_i",
            "Gram-Schmidt orthonormalisation of basis vectors",
            "Residual: r = v - P_S(v)  (impure component)",
            "Purity ratio: ||P_S(v)||^2 / ||v||^2",
            "Purification gain = purity - initial_purity_estimate",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P_S(v) = sum_i <v, e_i> * e_i  (projection onto subspace S)",
            "purity = ||P_S(v)||^2 / (||v||^2 + eps)",
            "residual = v - P_S(v)",
            "purification_gain = purity - 1/dim(v)",
            "quddus_score = tanh(purity * purification_gain + 1)",
        ]

    # ------------------------------------------------------------------
    # Helper: Gram-Schmidt orthonormalisation
    # ------------------------------------------------------------------

    def _gram_schmidt(self, basis: List[List[float]]) -> List[List[float]]:
        """Return orthonormal basis via Gram-Schmidt."""
        ortho = []
        for v in basis:
            u = v[:]
            for e in ortho:
                dot_ue = sum(u[i] * e[i] for i in range(len(u)))
                u = [u[i] - dot_ue * e[i] for i in range(len(u))]
            norm = math.sqrt(sum(x ** 2 for x in u))
            if norm > 1e-12:
                ortho.append([x / norm for x in u])
        return ortho

    def _dot(self, a: List[float], b: List[float]) -> float:
        return sum(a[i] * b[i] for i in range(min(len(a), len(b))))

    def _norm(self, v: List[float]) -> float:
        return math.sqrt(sum(x ** 2 for x in v))

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Project a vector onto the pure subspace.

        Parameters
        ----------
        inputs:
            vector         : List[float] — vector to purify.
            subspace_basis : List[List[float]] — basis vectors of pure subspace.

        Returns
        -------
        dict with keys:
            projected        : List[float] — projection onto subspace.
            residual         : List[float] — impure component.
            purity           : float — fraction of energy in subspace [0, 1].
            purification_gain: float.
            quddus_score     : float.
        """
        vector: List[float] = [float(x) for x in inputs.get("vector", [3.0, 4.0, 0.0])]
        basis_raw: List[List[float]] = inputs.get("subspace_basis", [[1.0, 0.0, 0.0]])

        dim = len(vector)
        # Ensure basis vectors have the same dimension
        basis = [[float(x) for x in b[:dim]] + [0.0] * max(0, dim - len(b)) for b in basis_raw]

        # Orthonormalise the basis
        ortho = self._gram_schmidt(basis)

        # Project
        projected = [0.0] * dim
        for e in ortho:
            coeff = self._dot(vector, e)
            projected = [projected[i] + coeff * e[i] for i in range(dim)]

        residual = [vector[i] - projected[i] for i in range(dim)]

        v_norm_sq = sum(x ** 2 for x in vector)
        p_norm_sq = sum(x ** 2 for x in projected)

        purity = p_norm_sq / (v_norm_sq + 1e-12)
        purification_gain = purity - (1.0 / max(dim, 1))

        quddus_score = math.tanh(purity * (purification_gain + 1.0))

        return {
            "projected": projected,
            "residual": residual,
            "purity": purity,
            "purification_gain": purification_gain,
            "quddus_score": quddus_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: projecting onto full space -> purity = 1
        r1 = self.compute({
            "vector": [1.0, 2.0, 3.0],
            "subspace_basis": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
        })
        checks.append({
            "name": "full_space_purity_one",
            "passed": abs(r1["purity"] - 1.0) < 1e-6,
            "detail": "Projecting onto the full space yields purity=1",
        })

        # Check 2: orthogonal vector -> purity ~0
        r2 = self.compute({
            "vector": [0.0, 0.0, 1.0],
            "subspace_basis": [[1.0, 0.0, 0.0]],
        })
        checks.append({
            "name": "orthogonal_vector_zero_purity",
            "passed": r2["purity"] < 1e-6,
            "detail": "Vector orthogonal to subspace has zero purity",
        })

        # Check 3: projected + residual == original vector
        r3 = self.compute({
            "vector": [3.0, 4.0, 0.0],
            "subspace_basis": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
        })
        recon = [r3["projected"][i] + r3["residual"][i] for i in range(3)]
        checks.append({
            "name": "reconstruction",
            "passed": all(abs(recon[i] - [3.0, 4.0, 0.0][i]) < 1e-9 for i in range(3)),
            "detail": "projected + residual == original vector",
        })

        # Check 4: Quranic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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
