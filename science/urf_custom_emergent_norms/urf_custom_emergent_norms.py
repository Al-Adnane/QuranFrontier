#!/usr/bin/env python3
"""'Urf Custom Emergent Norms (QSM-127)
Islamic Source: Classical fiqh maxim: "Al-'adah muhakkamah" (custom is authoritative), Ibn Nujaym al-Hanafi
Math Framework: Agent-based modeling, norm emergence, evolutionary game theory
"""
from typing import Any, Dict, List, Optional
import math
import random


class UrfCustomEmergentNorms:
    """'Urf (custom/convention) as emergent legal norms from agent-based social dynamics.

    In Islamic jurisprudence, 'urf (custom) can rise to the level of legal authority
    under the maxim "al-'adah muhakkamah" (custom is authoritative — Majallat al-Ahkam
    al-'Adliyyah, Article 36). This applies when a custom is widespread, stable,
    persistent, not contradicting explicit texts, and generally accepted.

    Mathematically, this maps to the emergence of stable norms in evolutionary game
    theory: a behavioral pattern becomes 'urf when it reaches Nash equilibrium — an
    Evolutionarily Stable Strategy (ESS) where no agent benefits from unilateral
    deviation. The legitimacy of 'urf tracks the stability and consensus of this ESS.

    Classical conditions for valid 'urf (Ibn Nujaym / al-Suyuti):
    1. Widespread (mutawatir) — emergent norm has high adoption rate
    2. Stable (mustamirr) — norm is robust to perturbation
    3. Pre-existing (sabiq) — norm predates the legal issue
    4. Non-contradicting (ghayr mukhalif) — does not conflict with nass
    """

    model_id = "QSM-127"
    islamic_source = (
        "Classical fiqh maxim: Al-'adah muhakkamah (custom is authoritative) — "
        "Majallat al-Ahkam al-'Adliyyah Article 36, Ibn Nujaym al-Hanafi: Al-Ashbah wa al-Naza'ir; "
        "Al-Suyuti: Al-Ashbah wa al-Naza'ir (al-qawa'id al-khams — five fundamental maxims); "
        "Quran 7:199 (khudh al-'afwa wa'mur bil-'urfi wa-a'rid 'an al-jahilin — command the 'urf/good)"
    )
    SCHOLARLY_TIER = "TIER_3_APPLIED"

    # ESS stability threshold — fraction of population that must adopt norm
    ESS_THRESHOLD = 0.8

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "'Urf Custom Emergent Norms"
        self.framework = "Agent-Based Modeling / Evolutionary Game Theory / Norm Emergence"
        self._rng_seed = config.get("seed", 42) if config else 42

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Agent behavioral state: b_i ∈ [0, 1] (0 = non-conforming, 1 = conforming to norm)",
            "Sigmoid adoption: P(adopt|context) = 1 / (1 + exp(-(Σ neighbor_b - threshold·n)))",
            "Mean field: b̄(t) = (1/N) Σ_i b_i(t) (population mean behavior)",
            "Replicator dynamics: ḃ_i = b_i · (f(b_i) - f̄) where f = fitness function",
            "Nash equilibrium: b* is NE iff no agent benefits from unilateral deviation",
            "ESS condition: b* is ESS iff f(b*, b*) > f(b, b*) for all b ≠ b*",
            "Urf stability: S = 1 - σ(b_final) / max(σ_initial, 1e-6) (variance reduction)",
            "Legitimacy: L = consensus_strength × stability × persistence",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Adoption probability: P(i adopts) = sigmoid(Σ_{j∈N(i)} b_j - threshold × |N(i)|)",
            "sigmoid(x) = 1 / (1 + exp(-x))",
            "Behavior update: b_i(t+1) = (1-α)·b_i(t) + α·P(adopt|t)",
            "Mean behavior: b̄ = (1/N) Σ b_i",
            "Consensus strength: CS = b̄ if b̄ > 0.5 else (1 - b̄)",
            "Variance: σ² = (1/N) Σ (b_i - b̄)²",
            "Urf stability: US = 1 - σ(final)/σ(initial) clamped to [0,1]",
            "ESS check: emergent_norm = b̄_final > adoption_threshold",
        ]

    @staticmethod
    def _sigmoid(x: float) -> float:
        """Stable sigmoid function."""
        if x >= 0:
            return 1.0 / (1.0 + math.exp(-x))
        else:
            ex = math.exp(x)
            return ex / (1.0 + ex)

    @staticmethod
    def _variance(values: List[float]) -> float:
        """Compute population variance."""
        n = len(values)
        if n == 0:
            return 0.0
        mean = sum(values) / n
        return sum((v - mean) ** 2 for v in values) / n

    def _simulate_norm_emergence(
        self,
        behaviors: List[float],
        rounds: int,
        threshold: float,
        rng: random.Random,
    ) -> Dict:
        """Simulate agent-based norm emergence over interaction rounds."""
        n = len(behaviors)
        if n == 0:
            return {"final_behaviors": [], "history": []}

        current = list(behaviors)
        history = [sum(current) / n]
        alpha = 0.3  # learning/update rate

        for _ in range(rounds):
            new_behaviors = []
            for i in range(n):
                # Each agent's adoption influenced by random subset of neighbors
                # (fully connected graph — mean field approximation)
                # Add small random perturbation for realism
                neighbor_sum = sum(current) - current[i]
                neighbor_count = n - 1

                if neighbor_count == 0:
                    adoption_prob = current[i]
                else:
                    # Normalized influence: compare mean neighbor behavior to threshold
                    mean_neighbor = neighbor_sum / neighbor_count
                    signal = (mean_neighbor - threshold) * neighbor_count * 0.5
                    adoption_prob = self._sigmoid(signal)

                # Update behavior toward adoption probability (gradient ascent with noise)
                noise = rng.gauss(0, 0.02)
                new_b = (1 - alpha) * current[i] + alpha * adoption_prob + noise
                new_behaviors.append(max(0.0, min(1.0, new_b)))

            current = new_behaviors
            history.append(sum(current) / n)

        return {
            "final_behaviors": current,
            "history": history,
            "rounds_simulated": rounds,
        }

    def compute(self, inputs: Dict) -> Dict:
        """Simulate 'urf emergence from agent behavior dynamics.

        Args:
            inputs: {
                'agents': list of {'id': str, 'behavior': float (0-1)},
                'interaction_rounds': int,
                'adoption_threshold': float (0-1, fraction needed to trigger adoption)
            }

        Returns:
            emergent_norm, consensus_strength, urf_stability, legitimacy_score
        """
        agents = inputs.get("agents", [])
        interaction_rounds = int(inputs.get("interaction_rounds", 20))
        adoption_threshold = float(inputs.get("adoption_threshold", 0.5))

        rng = random.Random(self._rng_seed)

        if not agents:
            return {
                "emergent_norm": 0.0,
                "consensus_strength": 0.0,
                "urf_stability": 0.0,
                "legitimacy_score": 0.0,
                "urf_grade": "No agents — norm cannot emerge",
            }

        # Extract initial behaviors
        initial_behaviors = [float(a.get("behavior", 0.5)) for a in agents]
        initial_mean = sum(initial_behaviors) / len(initial_behaviors)
        initial_variance = self._variance(initial_behaviors)

        # Run agent-based simulation
        sim_result = self._simulate_norm_emergence(
            initial_behaviors, interaction_rounds, adoption_threshold, rng
        )

        final_behaviors = sim_result["final_behaviors"]
        final_mean = sum(final_behaviors) / len(final_behaviors)
        final_variance = self._variance(final_behaviors)

        # Emergent norm: the final mean behavior level
        emergent_norm = final_mean

        # Consensus strength: how strongly agents agree
        # High consensus = low variance + mean close to 0 or 1
        consensus_strength = 1.0 - math.sqrt(final_variance)
        consensus_strength = max(0.0, min(1.0, consensus_strength))

        # 'Urf stability: variance reduction from initial to final
        if initial_variance > 1e-6:
            stability_ratio = 1.0 - (final_variance / initial_variance)
        else:
            # Already stable initially
            stability_ratio = 1.0
        urf_stability = max(0.0, min(1.0, stability_ratio))

        # ESS check: is emergent norm stable?
        is_ess = (emergent_norm > adoption_threshold + 0.1) or (emergent_norm < adoption_threshold - 0.1)

        # Legitimacy score: combines consensus, stability, and ESS
        legitimacy_score = (
            0.4 * consensus_strength
            + 0.4 * urf_stability
            + 0.2 * (1.0 if is_ess else 0.3)
        )
        legitimacy_score = max(0.0, min(1.0, legitimacy_score))

        # Classical 'urf conditions checklist
        urf_conditions = {
            "mutawatir_widespread": emergent_norm >= 0.6,
            "mustamirr_stable": urf_stability >= 0.5,
            "ess_nash_equilibrium": is_ess,
            "consensus_sufficient": consensus_strength >= 0.5,
        }
        conditions_met = sum(1 for v in urf_conditions.values() if v)

        # Islamic grade
        if conditions_met == 4 and legitimacy_score >= 0.7:
            urf_grade = "'Urf sahih (valid custom — meets all classical conditions)"
        elif conditions_met >= 3:
            urf_grade = "'Urf fasid marfud (invalid custom — some conditions unmet)"
        elif conditions_met >= 2:
            urf_grade = "Norms emerging — not yet 'urf (requires more stability)"
        else:
            urf_grade = "Khilaf (disagreement — no dominant norm has emerged)"

        # Behavior trajectory
        history = sim_result.get("history", [])

        return {
            "emergent_norm": round(emergent_norm, 4),
            "consensus_strength": round(consensus_strength, 4),
            "urf_stability": round(urf_stability, 4),
            "legitimacy_score": round(legitimacy_score, 4),
            "initial_mean_behavior": round(initial_mean, 4),
            "final_mean_behavior": round(final_mean, 4),
            "initial_variance": round(initial_variance, 4),
            "final_variance": round(final_variance, 4),
            "is_ess": is_ess,
            "urf_conditions": urf_conditions,
            "conditions_met": conditions_met,
            "urf_grade": urf_grade,
            "rounds_simulated": interaction_rounds,
            "num_agents": len(agents),
            "mean_trajectory": [round(v, 4) for v in history],
        }

    def verify(self) -> Dict:
        """Verify 'urf emergence model."""
        checks = []

        # Check 1: model_id
        checks.append({
            "check": "model_id_format",
            "passed": self.model_id == "QSM-127",
            "detail": f"model_id={self.model_id}",
        })

        # Check 2: Islamic source contains 'adah maxim
        checks.append({
            "check": "islamic_source_present",
            "passed": "muhakkamah" in self.islamic_source or "adah" in self.islamic_source.lower(),
            "detail": "Classical 'adah muhakkamah maxim referenced",
        })

        # Check 3: Unanimous agents → high consensus
        unanimous = self.compute({
            "agents": [{"id": str(i), "behavior": 0.9} for i in range(10)],
            "interaction_rounds": 5,
            "adoption_threshold": 0.5,
        })
        checks.append({
            "check": "unanimous_agents_high_consensus",
            "passed": unanimous["consensus_strength"] > 0.7,
            "detail": f"Unanimous agents → consensus={unanimous['consensus_strength']}",
        })

        # Check 4: Divided agents → lower consensus
        divided = self.compute({
            "agents": (
                [{"id": str(i), "behavior": 0.1} for i in range(5)]
                + [{"id": str(i + 5), "behavior": 0.9} for i in range(5)]
            ),
            "interaction_rounds": 5,
            "adoption_threshold": 0.5,
        })
        checks.append({
            "check": "divided_agents_lower_consensus_than_unanimous",
            "passed": divided["consensus_strength"] <= unanimous["consensus_strength"],
            "detail": (
                f"Divided consensus={divided['consensus_strength']}, "
                f"unanimous={unanimous['consensus_strength']}"
            ),
        })

        # Check 5: Required output keys
        required = {"emergent_norm", "consensus_strength", "urf_stability", "legitimacy_score"}
        checks.append({
            "check": "required_output_keys",
            "passed": required.issubset(unanimous.keys()),
            "detail": f"Keys: {list(unanimous.keys())}",
        })

        # Check 6: Sigmoid range [0,1]
        for x in [-10.0, -1.0, 0.0, 1.0, 10.0]:
            s = self._sigmoid(x)
            if not (0.0 <= s <= 1.0):
                checks.append({
                    "check": "sigmoid_range_valid",
                    "passed": False,
                    "detail": f"sigmoid({x}) = {s} out of range",
                })
                break
        else:
            checks.append({
                "check": "sigmoid_range_valid",
                "passed": True,
                "detail": "sigmoid outputs in [0,1] for test inputs",
            })

        all_passed = all(c["passed"] for c in checks)
        return {
            "valid": all_passed,
            "checks": checks,
            "model_id": self.model_id,
            "framework": self.framework,
        }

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
