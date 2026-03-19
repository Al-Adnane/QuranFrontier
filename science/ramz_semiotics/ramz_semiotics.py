#!/usr/bin/env python3
"""RamzSemiotics: Ramz (symbol/gesture) as semiotic sign - Peircean triangle.

Maryam 29 describes Maryam making a ramz (gesture/sign) directing people to
the infant Isa; Al-Imran 41 records Zakariyya receiving a ramz-prohibition
from speech. Both instances demonstrate the sign-object-interpretant triplet
of Peircean semiotics: the gesture (sign S) refers to a meaning (object O)
and produces an understanding in the receiver (interpretant I). Semiosis
chains model how each interpretant becomes a new sign.
"""
from typing import Any, Dict, List, Optional


class RamzSemiotics:
    """Peircean semiotic model of Quranic gesture/symbol.

    Islamic source: Quran Maryam:29 (Maryam's gesture to the infant);
    Al-Imran:41 (Zakariyya's gestural communication).
    """

    model_id = "QSM-662"
    islamic_source = "Quran Maryam:29; Al-Imran:41 (ramz as sign-object-interpretant triplet)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ramz Semiotics"
        self.framework = "Peircean semiotics, sign-object-interpretant triangle, semiosis chain"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Sign relation: (S, O, I) triplet — sign, object, interpretant",
            "Interpretant function: I = f(S, C) where C is context",
            "Semiosis chain: S_0 -> I_0 = S_1 -> I_1 = S_2 -> ...",
            "Sign fidelity: F = |I_received - I_intended| / |I_intended|",
            "Semiotic entropy: H = -sum_k p_k * log2(p_k) over interpretant distribution",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "sign_relation = (S, O, I)",
            "I = f(S, C)  (interpretant depends on sign and context)",
            "fidelity F = 1 - |I_r - I_i| / max(|I_i|, 1)",
            "chain_length = number of semiosis steps before stable interpretant",
            "semiotic_efficiency = F / chain_length",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute semiotic fidelity and chain metrics.

        Parameters
        ----------
        inputs:
            sign_strength     : float — salience/clarity of the sign [0,1].
            context_richness  : float — amount of shared context [0,1].
            chain_steps       : int   — number of re-interpretation steps.

        Returns
        -------
        dict with keys:
            interpretant_strength: estimated clarity of final interpretant.
            fidelity             : sign-to-interpretant fidelity [0,1].
            semiotic_efficiency  : fidelity per chain step.
            chain_steps          : steps used.
            sign_relation        : textual description of triplet.
        """
        sign_strength: float = float(inputs.get("sign_strength", 0.8))
        context_richness: float = float(inputs.get("context_richness", 0.7))
        chain_steps: int = max(1, int(inputs.get("chain_steps", 1)))

        sign_strength = max(0.0, min(1.0, sign_strength))
        context_richness = max(0.0, min(1.0, context_richness))

        # Interpretant strength after one step
        base_interpretant = sign_strength * (0.5 + 0.5 * context_richness)

        # Each additional re-interpretation step slightly degrades fidelity
        decay = 0.95 ** (chain_steps - 1)
        interpretant_strength = base_interpretant * decay

        fidelity = interpretant_strength / max(sign_strength, 1e-9)
        fidelity = max(0.0, min(1.0, fidelity))

        semiotic_efficiency = fidelity / chain_steps

        return {
            "interpretant_strength": interpretant_strength,
            "fidelity": fidelity,
            "semiotic_efficiency": semiotic_efficiency,
            "chain_steps": chain_steps,
            "sign_relation": f"(S={sign_strength:.2f}, O=referent, I={interpretant_strength:.2f})",
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: higher context -> higher fidelity
        r_low = self.compute({"sign_strength": 0.8, "context_richness": 0.1})
        r_high = self.compute({"sign_strength": 0.8, "context_richness": 0.9})
        checks.append({
            "name": "context_improves_fidelity",
            "passed": r_high["fidelity"] >= r_low["fidelity"],
            "detail": "Richer context yields higher semiotic fidelity",
        })

        # Check 2: fidelity in [0,1]
        checks.append({
            "name": "fidelity_range",
            "passed": 0.0 <= r_high["fidelity"] <= 1.0,
            "detail": "Fidelity is a valid [0,1] measure",
        })

        # Check 3: more chain steps -> lower efficiency
        r1 = self.compute({"sign_strength": 0.9, "context_richness": 0.8, "chain_steps": 1})
        r3 = self.compute({"sign_strength": 0.9, "context_richness": 0.8, "chain_steps": 3})
        checks.append({
            "name": "chain_degrades_efficiency",
            "passed": r1["semiotic_efficiency"] >= r3["semiotic_efficiency"],
            "detail": "Longer semiosis chain reduces per-step efficiency",
        })

        # Check 4: islamic source
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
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
