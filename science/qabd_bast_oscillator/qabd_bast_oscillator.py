#!/usr/bin/env python3
"""QabdBastOscillator: Spiritual contraction and expansion modelled as a damped harmonic oscillator.

Qabd (قبض) denotes spiritual contraction — a state of inward tightness, awe, and
fear in the presence of the Divine. Bast (بسط) denotes spiritual expansion — a state
of openness, joy, and hope. Al-Qushayri's Risala describes these as complementary
oscillatory states that alternate in the spiritual life. Here they are formalised as
the negative and positive phases of a damped harmonic oscillator, whose amplitude
decays exponentially as the practitioner progresses toward equilibrium (fana).
"""
from typing import Any, Dict, List, Optional
import math


class QabdBastOscillator:
    """Damped harmonic oscillator model of qabd/bast spiritual states.

    Islamic source: Al-Qushayri Risala — spiritual contraction (qabd) and
    expansion (bast) as complementary oscillatory phases of the spiritual heart.
    """

    model_id = "QSM-211"
    islamic_source = (
        "Al-Qushayri Risala — qabd (spiritual contraction) and bast (spiritual expansion) "
        "as alternating phases of the salik's inner state"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qabd Bast Oscillator"
        self.framework = "Damped harmonic oscillator, phase space, exponential envelope"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Damped oscillator: x(t) = A·exp(-γt)·cos(ω't + φ)",
            "Effective frequency: ω' = sqrt(ω² - γ²)  (underdamped regime)",
            "Phase space trajectory: (x(t), ẋ(t)) — spiral toward origin",
            "Energy envelope: E(t) = ½·A²·exp(-2γt)",
            "Qabd phase: x(t) < 0 (contraction); Bast phase: x(t) > 0 (expansion)",
            "Qabd/Bast ratio: τ_qabd / τ_bast — balance indicator",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "x(t) = A·exp(-γt)·cos(ω't + φ),  ω' = sqrt(ω² - γ²)",
            "ẋ(t) = -A·exp(-γt)·[γ·cos(ω't+φ) + ω'·sin(ω't+φ)]",
            "E(t) = ½·A²·exp(-2γt)  (mechanical energy analogue)",
            "score = 1 / (1 + |qabd_bast_ratio - 1|)  (balance measure)",
            "Underdamped condition: γ < ω",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def _effective_omega(self, omega: float, damping: float) -> float:
        """Return ω' = sqrt(ω²-γ²), clamped to avoid imaginary values."""
        disc = omega ** 2 - damping ** 2
        if disc <= 0.0:
            return 1e-9
        return math.sqrt(disc)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute oscillator trajectory and qabd/bast statistics.

        Parameters
        ----------
        inputs:
            amplitude : float — initial displacement A (default 1.0).
            omega     : float — natural angular frequency ω (default 2*pi).
            damping   : float — damping coefficient γ (default 0.1).
            t_values  : list  — time points at which to evaluate (default 0..4pi).

        Returns
        -------
        dict with keys:
            positions       : list of x(t) values.
            qabd_duration   : fraction of time in contraction (x < 0).
            bast_duration   : fraction of time in expansion (x > 0).
            energy          : mean mechanical energy over trajectory.
            qabd_bast_ratio : qabd_duration / bast_duration.
            score           : balance score ∈ (0,1].
        """
        amplitude: float = float(inputs.get("amplitude", 1.0))
        omega: float = float(inputs.get("omega", 2.0 * math.pi))
        damping: float = float(inputs.get("damping", 0.1))
        t_values: List[float] = inputs.get("t_values", None)

        if t_values is None:
            n_pts = 200
            t_max = 4.0 * math.pi
            t_values = [t_max * i / (n_pts - 1) for i in range(n_pts)]

        if damping < 0.0:
            damping = 0.0
        omega_prime = self._effective_omega(omega, damping)

        positions = [
            amplitude * math.exp(-damping * t) * math.cos(omega_prime * t)
            for t in t_values
        ]

        n = len(positions)
        qabd_count = sum(1 for x in positions if x < 0)
        bast_count = sum(1 for x in positions if x > 0)

        qabd_duration = qabd_count / n if n > 0 else 0.0
        bast_duration = bast_count / n if n > 0 else 0.0

        if bast_duration < 1e-12:
            qabd_bast_ratio = float("inf") if qabd_duration > 0 else 1.0
        else:
            qabd_bast_ratio = qabd_duration / bast_duration

        # Energy: ½ A² exp(-2γt) averaged over t_values
        energy_vals = [
            0.5 * amplitude ** 2 * math.exp(-2.0 * damping * t) for t in t_values
        ]
        energy = sum(energy_vals) / len(energy_vals) if energy_vals else 0.0

        # Score: balance between qabd and bast; 1 when perfectly equal
        ratio_finite = qabd_bast_ratio if math.isfinite(qabd_bast_ratio) else 1e6
        score = 1.0 / (1.0 + abs(ratio_finite - 1.0))

        return {
            "positions": positions,
            "qabd_duration": qabd_duration,
            "bast_duration": bast_duration,
            "energy": energy,
            "qabd_bast_ratio": qabd_bast_ratio,
            "score": score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: underdamped oscillator produces both positive and negative positions
        r = self.compute({"amplitude": 1.0, "omega": 2.0 * math.pi, "damping": 0.1})
        has_qabd = r["qabd_duration"] > 0
        has_bast = r["bast_duration"] > 0
        checks.append({
            "name": "both_phases_present",
            "passed": has_qabd and has_bast,
            "detail": "Underdamped oscillator exhibits both qabd and bast phases",
        })

        # Check 2: score in (0, 1]
        checks.append({
            "name": "score_range",
            "passed": 0.0 < r["score"] <= 1.0,
            "detail": "Balance score is in (0, 1]",
        })

        # Check 3: energy is non-negative
        checks.append({
            "name": "energy_nonneg",
            "passed": r["energy"] >= 0.0,
            "detail": "Mechanical energy analogue is non-negative",
        })

        # Check 4: higher damping → lower mean energy
        r_low = self.compute({"amplitude": 1.0, "omega": 2.0 * math.pi, "damping": 0.05})
        r_high = self.compute({"amplitude": 1.0, "omega": 2.0 * math.pi, "damping": 0.5})
        checks.append({
            "name": "damping_reduces_energy",
            "passed": r_low["energy"] > r_high["energy"],
            "detail": "Higher damping coefficient reduces mean energy",
        })

        # Check 5: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "Qushayri" in self.islamic_source or "qabd" in self.islamic_source.lower(),
            "detail": "Islamic source references qabd/bast tradition",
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
