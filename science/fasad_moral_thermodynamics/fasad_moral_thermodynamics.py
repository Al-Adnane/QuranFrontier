#!/usr/bin/env python3
"""FasadMoralThermodynamics: Moral thermodynamics of social corruption.

Fasad (فساد) — corruption on land and sea (Quran 30:41) — is modelled as
entropy increase in a social thermodynamic system. Divine guidance acts as
a negentropy source, reducing disorder. The framework draws from
non-equilibrium thermodynamics: entropy production rate σ = J·X
(thermodynamic flux times force), modified by a guidance term.

Key Quranic anchors:
  30:41: "Corruption (fasad) has appeared on land and sea because of what
          the hands of people have earned."
  87:16-17: "But you prefer the life of this world, while the Hereafter is
             better and more lasting."
  55:26: "Everyone upon the earth will perish (fana)."
"""
from typing import Any, Dict, List, Optional
import math


class FasadMoralThermodynamics:
    """Moral thermodynamics model: fasad as entropy production.

    Islamic source: Quran 30:41 (fasad on land and sea), 87:16-17 (fleeting
    vs enduring), 55:26 (everything perishes / fana).
    """

    model_id = "QSM-518"
    islamic_source = (
        "Quran 30:41 (fasad on land and sea), "
        "87:16-17 (fleeting vs enduring), 55:26 (everything perishes)"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Boltzmann constant (natural units, scaled to 1 for social system)
    K_B = 1.0

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Fasad Moral Thermodynamics"
        self.framework = (
            "Non-equilibrium thermodynamics, social entropy production, "
            "negentropy injection, fasad as disorder"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Gibbs entropy: S = -k Σ p_i ln(p_i)",
            "Entropy production: σ = J * X  (flux times thermodynamic force)",
            "Net entropy rate: dS/dt = σ_irr - σ_guidance",
            "Negentropy: ΔS_neg = -guidance_level * ln(n_agents)",
            "Equilibrium condition: dS/dt = 0  ↔  σ_irr = σ_guidance",
            "Fasad index: F_idx = max(0, dS/dt) / σ_max",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "S = -k Σ p_i ln p_i",
            "dS/dt = σ_irr - σ_guidance",
            "Negentropy ΔS_neg = -guidance_level * ln(n)",
            "Equilibrium when dS/dt = 0",
            "Fasad index = clamp(dS/dt, 0, ∞) / σ_max",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def _gibbs_entropy(self, probabilities: List[float]) -> float:
        """Shannon/Gibbs entropy S = -k Σ p_i ln(p_i)."""
        s = 0.0
        for p in probabilities:
            if p > 0:
                s -= p * math.log(p)
        return self.K_B * s

    def _uniform_entropy(self, n: int) -> float:
        """Maximum entropy for n equiprobable states: S_max = k ln(n)."""
        if n <= 1:
            return 0.0
        return self.K_B * math.log(n)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run moral thermodynamics simulation.

        Parameters
        ----------
        inputs:
            n_agents        : int   — number of social agents (default 100).
            guidance_level  : float — fractional negentropy from guidance [0,1] (default 0.7).
            initial_disorder: float — initial entropy fraction of maximum [0,1] (default 0.3).
            time_steps      : int   — simulation steps (default 10).

        Returns
        -------
        dict with keys:
            entropy_trajectory  : list of entropy values over time.
            final_entropy       : S at end of simulation.
            max_entropy         : S_max = k ln(n).
            fasad_index         : fraction of max entropy rate attributed to corruption.
            negentropy_rate     : σ_guidance per step.
            equilibrium_reached : bool — True if dS/dt ≈ 0 at end.
            disorder_fraction   : final_entropy / max_entropy.
        """
        n_agents: int = max(2, int(inputs.get("n_agents", 100)))
        guidance_level: float = max(0.0, min(1.0, float(inputs.get("guidance_level", 0.7))))
        initial_disorder: float = max(0.0, min(1.0, float(inputs.get("initial_disorder", 0.3))))
        time_steps: int = max(1, int(inputs.get("time_steps", 10)))

        s_max = self._uniform_entropy(n_agents)
        s_current = initial_disorder * s_max

        # Irreversible entropy production rate (autonomous disorder tendency)
        # σ_irr = (1 - disorder_fraction) * k  — more order → faster decay
        # Negentropy rate = guidance_level * ln(n)
        sigma_guidance = guidance_level * math.log(n_agents) if n_agents > 1 else 0.0

        entropy_trajectory: List[float] = [s_current]

        for _ in range(time_steps):
            disorder_fraction = s_current / s_max if s_max > 0 else 1.0
            # Irreversible entropy production increases with remaining order
            sigma_irr = (1.0 - disorder_fraction) * s_max * 0.1
            ds_dt = sigma_irr - sigma_guidance
            s_current = max(0.0, min(s_max, s_current + ds_dt))
            entropy_trajectory.append(s_current)

        final_entropy = entropy_trajectory[-1]
        disorder_fraction = final_entropy / s_max if s_max > 0 else 0.0

        # dS/dt at final state
        final_disorder = final_entropy / s_max if s_max > 0 else 1.0
        final_sigma_irr = (1.0 - final_disorder) * s_max * 0.1
        final_ds_dt = final_sigma_irr - sigma_guidance
        equilibrium_reached = abs(final_ds_dt) < 1e-6

        # Fasad index: extent to which irreversible production exceeds guidance
        fasad_rate = max(0.0, final_ds_dt)
        sigma_max = s_max * 0.1  # maximum possible σ_irr
        fasad_index = fasad_rate / sigma_max if sigma_max > 0 else 0.0

        return {
            "entropy_trajectory": entropy_trajectory,
            "final_entropy": final_entropy,
            "max_entropy": s_max,
            "fasad_index": fasad_index,
            "negentropy_rate": sigma_guidance,
            "equilibrium_reached": equilibrium_reached,
            "disorder_fraction": disorder_fraction,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: high guidance → lower final entropy than zero guidance
        r_guided = self.compute({"n_agents": 100, "guidance_level": 0.9,
                                 "initial_disorder": 0.5, "time_steps": 20})
        r_unguid = self.compute({"n_agents": 100, "guidance_level": 0.0,
                                 "initial_disorder": 0.5, "time_steps": 20})
        checks.append({
            "name": "guidance_reduces_entropy",
            "passed": r_guided["final_entropy"] <= r_unguid["final_entropy"],
            "detail": "Divine guidance reduces social entropy",
        })

        # Check 2: entropy trajectory length = time_steps + 1
        r = self.compute({"n_agents": 50, "guidance_level": 0.5,
                          "initial_disorder": 0.3, "time_steps": 10})
        checks.append({
            "name": "trajectory_length",
            "passed": len(r["entropy_trajectory"]) == 11,
            "detail": "Trajectory has time_steps+1 entries",
        })

        # Check 3: final entropy ≤ max entropy
        checks.append({
            "name": "entropy_bounded",
            "passed": r["final_entropy"] <= r["max_entropy"] + 1e-10,
            "detail": "Entropy never exceeds maximum",
        })

        # Check 4: disorder_fraction in [0, 1]
        checks.append({
            "name": "disorder_fraction_range",
            "passed": 0.0 <= r["disorder_fraction"] <= 1.0,
            "detail": "Disorder fraction is normalised",
        })

        # Check 5: Islamic source present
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
