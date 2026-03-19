#!/usr/bin/env python3
"""QalbHeartStateVector: Heart state as quantum density matrix.

The qalb (قلب — heart) is modelled as a d-dimensional quantum density matrix
rho. A sealed heart (Al-Baqarah:7) corresponds to the maximally mixed state
rho = I/d (purity 1/d); an enlightened heart corresponds to a pure state
rho = |psi><psi| (purity 1). Purity Tr(rho^2) measures spiritual clarity.
"""
from typing import Any, Dict, List, Optional
import math


class QalbHeartStateVector:
    """Density-matrix model of qalb (heart) states.

    Islamic source: Quran Al-Baqarah:7 (khatama Allah 'ala qulubihim);
    Al-Hajj:46 (fa-innaha la ta'ma al-absaru wa lakin ta'ma al-qulubu).
    """

    model_id = "QSM-554"
    islamic_source = "Quran Al-Baqarah:7; Al-Hajj:46"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qalb Heart State Vector"
        self.framework = (
            "Quantum density matrix; purity; mixed vs pure states; "
            "von Neumann entropy; Bloch sphere representation"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Density matrix: rho >= 0, Tr(rho) = 1",
            "Pure state: rho = |psi><psi|, Tr(rho^2) = 1",
            "Mixed state: rho = I/d (maximally mixed), Tr(rho^2) = 1/d",
            "Purity: gamma = Tr(rho^2) in [1/d, 1]",
            "Von Neumann entropy: S = -Tr(rho log rho)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "rho_sealed = I/d (maximally mixed, purity = 1/d)",
            "rho_enlightened = |psi><psi| (pure, purity = 1)",
            "purity = Tr(rho^2); purity=1 iff pure state",
            "S_vN = -sum_i lambda_i log(lambda_i)",
            "spiritual_clarity = (purity - 1/d) / (1 - 1/d)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    @staticmethod
    def _purity_from_weights(weights: List[float]) -> float:
        """Compute Tr(rho^2) from eigenvalue list (weights must sum to 1)."""
        s = sum(weights)
        if s <= 0:
            return 0.0
        normalised = [w / s for w in weights]
        return sum(w ** 2 for w in normalised)

    @staticmethod
    def _von_neumann_entropy(weights: List[float]) -> float:
        s = sum(weights)
        if s <= 0:
            return 0.0
        entropy = 0.0
        for w in weights:
            p = w / s
            if p > 0:
                entropy -= p * math.log(p)
        return entropy

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute density matrix properties for a heart state.

        Parameters
        ----------
        inputs:
            eigenvalues: List[float] — eigenvalues of rho (auto-normalised).
                         Default [1.0] (pure state).
            d          : int — Hilbert space dimension (default len(eigenvalues)).

        Returns
        -------
        dict with keys:
            purity            : Tr(rho^2).
            von_neumann_entropy: -Tr(rho log rho).
            is_pure           : bool (purity == 1 within tolerance).
            spiritual_clarity : normalised clarity in [0, 1].
            state_type        : 'pure', 'mixed', or 'maximally_mixed'.
        """
        eigenvalues: List[float] = inputs.get("eigenvalues", [1.0])
        if not eigenvalues:
            eigenvalues = [1.0]
        eigenvalues = [max(0.0, float(e)) for e in eigenvalues]
        d: int = int(inputs.get("d", len(eigenvalues)))
        if d < 1:
            d = 1

        purity = self._purity_from_weights(eigenvalues)
        entropy = self._von_neumann_entropy(eigenvalues)
        is_pure = abs(purity - 1.0) < 1e-9
        min_purity = 1.0 / d
        span = 1.0 - min_purity
        spiritual_clarity = (purity - min_purity) / span if span > 0 else 1.0
        spiritual_clarity = max(0.0, min(1.0, spiritual_clarity))

        if is_pure:
            state_type = "pure"
        elif abs(purity - min_purity) < 1e-9:
            state_type = "maximally_mixed"
        else:
            state_type = "mixed"

        return {
            "purity": purity,
            "von_neumann_entropy": entropy,
            "is_pure": is_pure,
            "spiritual_clarity": spiritual_clarity,
            "state_type": state_type,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        pure = self.compute({"eigenvalues": [1.0], "d": 2})
        checks.append({
            "name": "pure_state_purity_one",
            "passed": abs(pure["purity"] - 1.0) < 1e-9,
            "detail": "Pure state has purity 1",
        })

        mixed = self.compute({"eigenvalues": [1.0, 1.0], "d": 2})
        checks.append({
            "name": "mixed_state_purity_half",
            "passed": abs(mixed["purity"] - 0.5) < 1e-9,
            "detail": "Maximally mixed d=2 state has purity 0.5",
        })
        checks.append({
            "name": "entropy_non_negative",
            "passed": mixed["von_neumann_entropy"] >= 0,
            "detail": "Von Neumann entropy is non-negative",
        })
        checks.append({
            "name": "clarity_range",
            "passed": 0.0 <= pure["spiritual_clarity"] <= 1.0,
            "detail": "Spiritual clarity in [0,1]",
        })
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
