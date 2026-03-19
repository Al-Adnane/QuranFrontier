#!/usr/bin/env python3
"""GhaybProbabilityAmplitude: Ghayb (unseen) as quantum probability amplitude.

Al-Ghayb (الغيب) is the unseen realm known only to Allah (Al-An'am:59).
It is modelled as a superposition of quantum states: |psi_ghayb> = sum_i alpha_i |i>.
The probability of each outcome is |alpha_i|^2. Upon divine disclosure
(observation), the state collapses to a definite outcome — mirroring how
only Allah can resolve ghayb into shahada (witnessed).
"""
from typing import Any, Dict, List, Optional
import math


class GhaybProbabilityAmplitude:
    """Quantum amplitude model of the unseen (ghayb).

    Islamic source: Quran Al-Baqarah:3 (yu'minuna bil-ghayb);
    Al-An'am:59 (wa 'indahu mafatihu al-ghayb la ya'lamuha illa huwa).
    """

    model_id = "QSM-556"
    islamic_source = "Quran Al-Baqarah:3; Al-An'am:59"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ghayb Probability Amplitude"
        self.framework = (
            "Quantum superposition; probability amplitude; "
            "Born rule; wavefunction collapse; measurement"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "|psi_ghayb> = sum_i alpha_i |i>  (superposition)",
            "P(i) = |alpha_i|^2  (Born rule)",
            "Normalisation: sum_i |alpha_i|^2 = 1",
            "Collapse: measurement -> definite outcome i with prob P(i)",
            "Entropy of ghayb: H = -sum_i P(i) log P(i)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "|psi_ghayb> = sum_i alpha_i|i>",
            "P(i) = |alpha_i|^2",
            "sum_i P(i) = 1 (normalisation)",
            "Shannon entropy: H = -sum_i P(i) log2 P(i)",
            "ghayb_score = H / log2(d)  (normalised uncertainty)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute ghayb superposition properties.

        Parameters
        ----------
        inputs:
            amplitudes : List[float] — real amplitudes alpha_i (auto-normalised).
                         Default [0.6, 0.8] (2-state system).

        Returns
        -------
        dict with keys:
            probabilities   : normalised Born-rule probabilities.
            entropy_bits    : Shannon entropy in bits.
            ghayb_score     : entropy / log2(d) in [0, 1].
            most_likely     : index of most probable outcome.
            is_collapsed    : bool — True if one prob == 1 (post-measurement).
        """
        amplitudes: List[float] = inputs.get("amplitudes", [0.6, 0.8])
        if not amplitudes:
            amplitudes = [1.0]
        amplitudes = [float(a) for a in amplitudes]

        norm_sq = sum(a ** 2 for a in amplitudes)
        if norm_sq <= 0:
            norm_sq = 1.0
        probabilities = [a ** 2 / norm_sq for a in amplitudes]

        d = len(probabilities)
        entropy = 0.0
        for p in probabilities:
            if p > 0:
                entropy -= p * math.log2(p)

        max_entropy = math.log2(d) if d > 1 else 1.0
        ghayb_score = entropy / max_entropy if max_entropy > 0 else 0.0

        most_likely = probabilities.index(max(probabilities))
        is_collapsed = any(abs(p - 1.0) < 1e-9 for p in probabilities)

        return {
            "probabilities": probabilities,
            "entropy_bits": entropy,
            "ghayb_score": ghayb_score,
            "most_likely": most_likely,
            "is_collapsed": is_collapsed,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"amplitudes": [1.0, 1.0, 1.0, 1.0]})
        checks.append({
            "name": "probabilities_sum_one",
            "passed": abs(sum(r["probabilities"]) - 1.0) < 1e-9,
            "detail": "Probabilities normalised to 1",
        })
        checks.append({
            "name": "max_entropy_uniform",
            "passed": abs(r["ghayb_score"] - 1.0) < 1e-9,
            "detail": "Uniform distribution has maximum ghayb score",
        })
        rc = self.compute({"amplitudes": [1.0, 0.0]})
        checks.append({
            "name": "collapsed_state",
            "passed": rc["is_collapsed"] is True,
            "detail": "Single-outcome state is collapsed",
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
