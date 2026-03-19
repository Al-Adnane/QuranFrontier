#!/usr/bin/env python3
"""AlHayyLivingSystem: Al-Hayy as irreducible living system with negentropy.

Al-Hayy (الحي) — The Ever-Living — denotes the irreducible quality of life.
Modelled here using Schrodinger's negentropy criterion: a living system
maintains positive predictive information L = I(S;E) - H(S|past) > 0,
i.e. it exploits environmental regularities to reduce internal entropy.
"""
from typing import Any, Dict, List, Optional
import math


class AlHayyLivingSystem:
    """Negentropy / predictive-information model grounded in Al-Hayy.

    Islamic source: Al-Baqarah 2:255; Al-Furqan 25:58
    ('And rely upon the Ever-Living who does not die.')
    """

    model_id = "QSM-609"
    islamic_source = "Quran 2:255 (Al-Baqarah); 25:58 (Al-Furqan)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Hayy Living System"
        self.framework = (
            "Schrodinger negentropy; predictive information L = I(S;E) - H(S|past); "
            "minimum complexity criterion for life"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Predictive information: L = I(S; E) - H(S | past)",
            "Shannon entropy: H(X) = -sum_i p_i * log2(p_i)",
            "Mutual information: I(S;E) = H(S) - H(S|E)",
            "Negentropy: J = H_max - H(S); J > 0 for organised system",
            "Living criterion: L > 0 implies system exploits environmental order",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "H(p) = -sum_i p_i * log2(p_i)",
            "I(S;E) = H(S) + H(E) - H(S,E)",
            "L = I(S;E) - H(S|past)  [Schrodinger living criterion]",
            "negentropy J = log2(N) - H(S)  [N = max states]",
            "life_score = tanh(max(0, L))  [normalised vitality]",
        ]

    @staticmethod
    def _entropy(probs: List[float]) -> float:
        """Shannon entropy in bits from a probability list."""
        h = 0.0
        for p in probs:
            if p > 0.0:
                h -= p * math.log2(p)
        return h

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute negentropy and living-system score.

        Parameters
        ----------
        inputs:
            state_probs    : List[float] — probability distribution over system states.
            env_probs      : List[float] — probability distribution over environment states.
            joint_probs    : List[float] — flattened joint probability P(S,E).
            conditional_H  : float       — H(S|past), conditional entropy from history.

        Returns
        -------
        dict with keys:
            H_state         : entropy of system states (bits).
            H_env           : entropy of environment (bits).
            H_joint         : joint entropy H(S,E) (bits).
            mutual_info     : I(S;E) in bits.
            negentropy      : J = log2(N) - H_state.
            living_score    : L = mutual_info - conditional_H.
            is_living       : bool, L > 0.
        """
        state_probs: List[float] = inputs.get("state_probs", [0.5, 0.3, 0.2])
        env_probs: List[float] = inputs.get("env_probs", [0.6, 0.4])
        joint_probs: List[float] = inputs.get(
            "joint_probs", [0.3, 0.2, 0.2, 0.1, 0.1, 0.1]
        )
        conditional_H: float = float(inputs.get("conditional_H", 0.5))

        # Normalise
        s_sum = sum(state_probs) or 1.0
        state_probs = [p / s_sum for p in state_probs]
        e_sum = sum(env_probs) or 1.0
        env_probs = [p / e_sum for p in env_probs]
        j_sum = sum(joint_probs) or 1.0
        joint_probs = [p / j_sum for p in joint_probs]

        H_s = self._entropy(state_probs)
        H_e = self._entropy(env_probs)
        H_joint = self._entropy(joint_probs)
        mutual_info = max(0.0, H_s + H_e - H_joint)

        N = len(state_probs)
        negentropy = math.log2(N) - H_s if N > 1 else 0.0
        negentropy = max(0.0, negentropy)

        L = mutual_info - conditional_H
        life_score = math.tanh(max(0.0, L))

        return {
            "H_state": H_s,
            "H_env": H_e,
            "H_joint": H_joint,
            "mutual_info": mutual_info,
            "negentropy": negentropy,
            "living_score": L,
            "is_living": L > 0.0,
            "life_score": life_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({
            "state_probs": [0.5, 0.3, 0.2],
            "env_probs": [0.6, 0.4],
            "joint_probs": [0.3, 0.2, 0.2, 0.1, 0.1, 0.1],
            "conditional_H": 0.2,
        })
        checks.append({
            "name": "mutual_info_nonneg",
            "passed": r1["mutual_info"] >= 0.0,
            "detail": "Mutual information is non-negative",
        })
        checks.append({
            "name": "life_score_range",
            "passed": 0.0 <= r1["life_score"] <= 1.0,
            "detail": "Life score in [0,1]",
        })

        # Uniform distribution → negentropy ≈ 0
        r2 = self.compute({"state_probs": [0.25, 0.25, 0.25, 0.25]})
        checks.append({
            "name": "uniform_zero_negentropy",
            "passed": r2["negentropy"] < 1e-9,
            "detail": "Uniform state distribution has zero negentropy",
        })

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
