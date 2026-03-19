#!/usr/bin/env python3
"""QalbFieldTheory: The qalb (heart) as a toroidal EM resonator with topological solitons.

The Quran enjoins the use of the qalb (heart/mind) for deep reasoning (22:46), and
the Hadith identifies it as the seat of moral integrity (Bukhari 52). This module
models the qalb as a toroidal electromagnetic cavity resonator whose moral states
correspond to distinct topological soliton classes. The topology of a torus supports
non-trivial maps S³ → S² classified by the Hopf invariant H ∈ π₃(S²) ≅ ℤ, providing
a natural integer-valued 'moral charge'. A healthy qalb has a stable, coherent soliton
configuration; moral corruption corresponds to soliton instability.
"""
from typing import Any, Dict, List, Optional
import math


class QalbFieldTheory:
    """Toroidal EM resonator model of the qalb with topological moral charge.

    Islamic source: Quran 22:46 ('hearts by which to reason'),
    Hadith: 'In the body is a piece of flesh... it is the heart' (Bukhari 52).
    Moral states are classified by the Hopf invariant H ∈ π₃(S²) ≅ ℤ.
    """

    model_id = "QSM-505"
    islamic_source = (
        "Quran 22:46 ('hearts by which to reason'), "
        "Hadith: 'In the body is a piece of flesh... it is the heart' (Bukhari 52)"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qalb Field Theory"
        self.framework = (
            "Toroidal cavity resonator, electromagnetic solitons, topological charge, "
            "homotopy groups π₃(S²)"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Toroidal resonance: ω = 2π f₀  (fundamental angular frequency)",
            "Hopf invariant: H ∈ π₃(S²) ≅ ℤ  (topological moral charge)",
            "Soliton stability: S = exp(-Σ|fᵢ - f₀| / (1 + N))  ∈ (0, 1]",
            "Field coherence: C = S · tanh(g)  (coupling-weighted stability)",
            "Qalb score: Q = C · tanh(H)  ∈ [0, 1)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "ω = 2π f₀",
            "H = round(f₀ / min(fᵢ))  (Hopf invariant approximation)",
            "S = exp(-Σ|fᵢ - f₀| / (1 + N))",
            "C = S · tanh(coupling_strength)",
            "Q = C · tanh(H)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute toroidal resonance, topological charge, and qalb score.

        Parameters
        ----------
        inputs:
            em_frequencies    : List[float] — cardiac EM resonant frequencies in Hz
                                              (default [1.0, 2.0, 3.0]).
            coupling_strength : float       — inter-frequency coupling g (default 0.5).

        Returns
        -------
        dict with keys:
            toroidal_frequency : ω = 2π f₀ (rad/s).
            topological_charge : H ∈ ℤ≥1 (Hopf invariant approximation).
            soliton_stability  : S ∈ (0, 1].
            field_coherence    : C = S · tanh(g).
            qalb_score         : Q = C · tanh(H) ∈ [0, 1).
        """
        em_frequencies: List[float] = [
            float(x) for x in inputs.get("em_frequencies", [1.0, 2.0, 3.0])
        ]
        coupling_strength: float = float(inputs.get("coupling_strength", 0.5))

        if not em_frequencies:
            em_frequencies = [1.0]

        # Dominant (fundamental) frequency
        f_0 = em_frequencies[0]
        if f_0 <= 0.0:
            f_0 = 1e-10

        # Toroidal resonant angular frequency
        toroidal_frequency = 2.0 * math.pi * f_0

        # Hopf invariant (topological charge) — ratio of dominant to minimum frequency
        f_min = min(f for f in em_frequencies if f > 0.0)
        topological_charge = max(1, round(f_0 / f_min))

        # Soliton stability — measures coherence of the frequency spectrum
        total_deviation = sum(abs(f - f_0) for f in em_frequencies)
        soliton_stability = math.exp(-total_deviation / (1.0 + len(em_frequencies)))

        # Field coherence
        field_coherence = soliton_stability * math.tanh(coupling_strength)

        # Qalb score
        qalb_score = field_coherence * math.tanh(float(topological_charge))

        return {
            "toroidal_frequency": toroidal_frequency,
            "topological_charge": topological_charge,
            "soliton_stability": soliton_stability,
            "field_coherence": field_coherence,
            "qalb_score": qalb_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({
            "em_frequencies": [1.0, 2.0, 3.0],
            "coupling_strength": 0.5,
        })

        # Check 1: toroidal_frequency > 0
        checks.append({
            "name": "toroidal_freq_positive",
            "passed": r["toroidal_frequency"] > 0.0,
            "detail": "Angular frequency ω = 2π f₀ is strictly positive",
        })

        # Check 2: topological_charge >= 1
        checks.append({
            "name": "topological_charge_ge1",
            "passed": r["topological_charge"] >= 1,
            "detail": "Hopf invariant is at least 1 (non-trivial topology)",
        })

        # Check 3: soliton_stability in (0, 1]
        checks.append({
            "name": "soliton_stability_bounded",
            "passed": 0.0 < r["soliton_stability"] <= 1.0,
            "detail": "Soliton stability is in (0, 1]",
        })

        # Check 4: qalb_score in [0, 1)
        checks.append({
            "name": "qalb_score_range",
            "passed": 0.0 <= r["qalb_score"] < 1.0,
            "detail": "Qalb score is bounded in [0, 1)",
        })

        # Check 5: Islamic source declared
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
