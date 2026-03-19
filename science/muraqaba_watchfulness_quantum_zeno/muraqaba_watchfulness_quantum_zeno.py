#!/usr/bin/env python3
"""Muraqaba Watchfulness Quantum Zeno Effect (QSM-124)
Islamic Source: Sufi tradition (Ibn Ata'illah, Al-Ghazali); Quran 58:7
Math Framework: Quantum Zeno effect, continuous measurement theory, decoherence suppression
"""
from typing import Any, Dict, List, Optional
import math


class MuraqabaWatchfulnessQuantumZeno:
    """Muraqaba (spiritual watchfulness) as quantum Zeno effect.

    The quantum Zeno effect states that frequent observation of a quantum system
    prevents its decay — the more often you measure/observe, the slower the system
    evolves away from its initial state. This maps perfectly to the Sufi practice of
    muraqaba (continuous vigilant awareness of Allah's watchfulness): sustained
    spiritual attention freezes moral and spiritual decay.

    Al-Ghazali describes muraqaba as "the heart's knowledge that Allah sees it at
    every moment" — precisely the condition of continuous measurement in quantum
    mechanics. Ibn Ata'illah: "Do not leave the remembrance (dhikr) because you
    don't feel present in it; for your heedlessness of dhikr is worse than heedlessness
    in dhikr."

    Mathematical correspondence:
    - Spiritual state ↔ quantum state amplitude
    - Spiritual decay ↔ decoherence / state decay rate Γ
    - Observation frequency ↔ measurement frequency ν
    - Muraqaba index ↔ Zeno suppression factor
    """

    model_id = "QSM-124"
    islamic_source = (
        "Quran 58:7 (ma yakunu min najwa thalathatin illa huwa rabi'uhum — He is the fourth of three); "
        "Al-Ghazali: Ihya Ulum al-Din (muraqaba as heart's awareness of divine observation); "
        "Ibn Ata'illah al-Iskandari: Al-Hikam (continuous divine watchfulness prevents spiritual decay); "
        "Hadith: Al-ihsan an ta'bud Allaha ka-annaka tarahu (worship Allah as if you see Him — Bukhari, Muslim)"
    )
    SCHOLARLY_TIER = "TIER_3_APPLIED"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Muraqaba Watchfulness Quantum Zeno"
        self.framework = "Quantum Zeno Effect / Continuous Measurement Theory"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Quantum Zeno survival probability: P_N(t) = [cos²(Ωt/N)]^N → 1 as N → ∞",
            "Zeno limit: infinite observation frequency freezes quantum state evolution",
            "Effective decay rate: Γ_eff = Γ / (1 + ν/Γ) where ν = observation frequency",
            "Zeno limit: Γ_eff → 0 as ν → ∞ (continuous muraqaba eliminates decay)",
            "No-observation limit: Γ_eff → Γ as ν → 0 (unguarded decay at full rate)",
            "Zeno suppression: Z = ν / (Γ + ν) ∈ [0, 1]",
            "Muraqaba index: MI = Z = ν/(Γ + ν) (0 = no muraqaba, 1 = perfect muraqaba)",
            "Spiritual state after time t: S(t) = S_0 · exp(-Γ_eff · t)",
            "Consciousness stabilization: CS = S(t)/S_0 = exp(-Γ_eff · t)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Zeno survival: P_N = [cos²(Ωt/N)]^N → exp(-Ω²t²/N) → 1 as N→∞",
            "Effective decay: Γ_eff = Γ / (1 + ν/Γ)",
            "Zeno suppression: Z = ν / (Γ + ν)",
            "State evolution: S(t) = S_0 · exp(-Γ_eff · t)",
            "Consciousness stabilization: CS = exp(-Γ_eff · t)",
            "Muraqaba index: MI = Z = ν/(Γ + ν) ∈ [0, 1]",
            "Full Zeno: ν → ∞ → Γ_eff → 0, MI → 1, CS → S_0",
            "sinc reference: sinc(x) = sin(πx)/(πx) (used in discrete survival prob)",
        ]

    @staticmethod
    def _sinc(x: float) -> float:
        """Normalized sinc: sinc(x) = sin(πx)/(πx), sinc(0) = 1."""
        if abs(x) < 1e-10:
            return 1.0
        return math.sin(math.pi * x) / (math.pi * x)

    def compute(self, inputs: Dict) -> Dict:
        """Compute Quantum Zeno suppression of spiritual decay under muraqaba.

        Args:
            inputs: {
                'spiritual_state': float (0-1, initial spiritual level),
                'decay_rate': float (Γ, natural rate of spiritual decay > 0),
                'observation_frequency': float (ν, muraqaba intensity — observations/unit time)
            }

        Returns:
            effective_decay, zeno_suppression, muraqaba_index, consciousness_stabilization
        """
        spiritual_state = float(inputs.get("spiritual_state", 0.8))
        decay_rate = float(inputs.get("decay_rate", 0.5))
        observation_frequency = float(inputs.get("observation_frequency", 1.0))

        # Clamp inputs to physical range
        spiritual_state = max(0.0, min(1.0, spiritual_state))
        decay_rate = max(1e-6, decay_rate)
        observation_frequency = max(1e-6, observation_frequency)

        # Quantum Zeno effective decay rate
        # Physical Zeno formula: Γ_eff = Γ / (1 + ν/Γ)
        # - As ν → ∞ (infinite observation): Γ_eff → 0 (perfect Zeno freezing)
        # - As ν → 0 (no observation): Γ_eff → Γ (unimpeded decay)
        # This correctly models muraqaba: more watchfulness = less spiritual decay
        effective_decay = decay_rate / (1.0 + observation_frequency / decay_rate)

        # Zeno suppression factor: fraction of decay suppressed
        # Z = 1 - Γ_eff/Γ = (ν/Γ) / (1 + ν/Γ) = ν / (Γ + ν)
        zeno_suppression = observation_frequency / (decay_rate + observation_frequency)
        zeno_suppression = max(0.0, min(1.0, zeno_suppression))

        # sinc_val kept for reference (used in discrete survival probability)
        zeno_argument = decay_rate / (2.0 * observation_frequency)
        sinc_val = self._sinc(zeno_argument)

        # Muraqaba index: same as Zeno suppression (1 = perfect muraqaba)
        muraqaba_index = zeno_suppression

        # Consciousness stabilization: spiritual state after unit time (t=1)
        # S(1) = S_0 · exp(-Γ_eff · 1)
        consciousness_stabilization = spiritual_state * math.exp(-effective_decay)
        consciousness_stabilization = max(0.0, min(1.0, consciousness_stabilization))

        # Compare to un-monitored decay (no muraqaba)
        unmonitored_state = spiritual_state * math.exp(-decay_rate)
        state_preserved = (
            consciousness_stabilization - unmonitored_state
        ) / max(1e-6, spiritual_state)
        state_preserved = max(0.0, min(1.0, state_preserved))

        # Zeno survival probability using discrete approximation
        # P_N = [cos²(Ωt/N)]^N with Ω ≈ decay_rate^0.5, t=1, N = observation_frequency
        N = max(1.0, observation_frequency)
        omega = math.sqrt(decay_rate)
        t = 1.0
        cos_arg = omega * t / N
        # Clamp to prevent domain error
        cos_arg = min(math.pi / 2 - 1e-6, cos_arg)
        zeno_survival = (math.cos(cos_arg) ** 2) ** N

        # Islamic grading of muraqaba
        if muraqaba_index >= 0.85:
            muraqaba_grade = "muraqabat al-mushahadah (station of direct witnessing)"
        elif muraqaba_index >= 0.65:
            muraqaba_grade = "muraqabat al-muqarrabin (watchfulness of the near ones)"
        elif muraqaba_index >= 0.4:
            muraqaba_grade = "muraqabat al-abrar (watchfulness of the righteous)"
        elif muraqaba_index >= 0.2:
            muraqaba_grade = "muraqabat al-muta'allimin (watchfulness of the learners)"
        else:
            muraqaba_grade = "ghafla (heedlessness — muraqaba not yet established)"

        return {
            "effective_decay": round(effective_decay, 6),
            "zeno_suppression": round(zeno_suppression, 4),
            "muraqaba_index": round(muraqaba_index, 4),
            "consciousness_stabilization": round(consciousness_stabilization, 4),
            "zeno_survival_probability": round(zeno_survival, 4),
            "unmonitored_state": round(unmonitored_state, 4),
            "additional_state_preserved": round(state_preserved, 4),
            "sinc_value": round(sinc_val, 6),
            "zeno_argument": round(zeno_argument, 4),
            "input_spiritual_state": spiritual_state,
            "input_decay_rate": decay_rate,
            "input_observation_frequency": observation_frequency,
            "muraqaba_grade": muraqaba_grade,
        }

    def verify(self) -> Dict:
        """Verify Quantum Zeno mathematical properties."""
        checks = []

        # Check 1: model_id
        checks.append({
            "check": "model_id_format",
            "passed": self.model_id == "QSM-124",
            "detail": f"model_id={self.model_id}",
        })

        # Check 2: sinc(0) = 1
        checks.append({
            "check": "sinc_zero_equals_one",
            "passed": abs(self._sinc(0.0) - 1.0) < 1e-10,
            "detail": f"sinc(0) = {self._sinc(0.0)}",
        })

        # Check 3: High observation frequency → low effective decay (Zeno effect active)
        high_obs = self.compute({
            "spiritual_state": 0.9,
            "decay_rate": 0.5,
            "observation_frequency": 100.0,
        })
        low_obs = self.compute({
            "spiritual_state": 0.9,
            "decay_rate": 0.5,
            "observation_frequency": 0.1,
        })
        checks.append({
            "check": "high_obs_reduces_effective_decay",
            "passed": high_obs["effective_decay"] < low_obs["effective_decay"],
            "detail": (
                f"ν=100 Γ_eff={high_obs['effective_decay']}, "
                f"ν=0.1 Γ_eff={low_obs['effective_decay']}"
            ),
        })

        # Check 4: High observation frequency → higher muraqaba index
        checks.append({
            "check": "high_obs_high_muraqaba_index",
            "passed": high_obs["muraqaba_index"] > low_obs["muraqaba_index"],
            "detail": (
                f"ν=100 MI={high_obs['muraqaba_index']}, "
                f"ν=0.1 MI={low_obs['muraqaba_index']}"
            ),
        })

        # Check 5: Zero decay rate → effective decay near zero regardless of observation
        zero_decay = self.compute({
            "spiritual_state": 0.9,
            "decay_rate": 1e-6,
            "observation_frequency": 1.0,
        })
        checks.append({
            "check": "zero_decay_rate_handled",
            "passed": zero_decay["effective_decay"] < 1e-3,
            "detail": f"Γ→0 gives Γ_eff={zero_decay['effective_decay']}",
        })

        # Check 6: Required output keys
        required = {"effective_decay", "zeno_suppression", "muraqaba_index", "consciousness_stabilization"}
        checks.append({
            "check": "required_output_keys",
            "passed": required.issubset(high_obs.keys()),
            "detail": f"Keys: {list(high_obs.keys())}",
        })

        # Check 7: Islamic source contains Quran 58:7
        checks.append({
            "check": "quran_58_7_referenced",
            "passed": "58:7" in self.islamic_source,
            "detail": "Quran 58:7 attribution verified",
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
