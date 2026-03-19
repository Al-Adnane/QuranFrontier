#!/usr/bin/env python3
"""AsbabIfkDefamationProbability: Bayesian reputation update model (QSM-749).

Occasion of Revelation: Al-Nur 24:11. The incident of al-Ifk involved false
accusations against Aisha (may Allah be pleased with her). The verses revealed
declared her innocence through divine testimony, completely overriding the
probabilistic uncertainty. Modelled as Bayesian updating where divine testimony
constitutes a likelihood ratio of infinity, collapsing guilt probability to zero.
"""
from typing import Any, Dict, List, Optional


class AsbabIfkDefamationProbability:
    """Bayesian reputation update model for the incident of al-Ifk.

    Islamic source: أسباب نزول النور:١١ — حادثة الإفك وتبرئة عائشة رضي الله
    عنها — أسباب النزول للواحدي.
    """

    model_id = "QSM-749"
    islamic_source = (
        "أسباب نزول النور:١١ — حادثة الإفك وتبرئة عائشة رضي الله عنها "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Ifk Defamation Probability"
        self.framework = (
            "Bayesian reputation update: posterior probability of innocence given revelation"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Prior: P(innocent) = prior_reputation ∈ [0, 1]",
            "Witness likelihood: L(witnesses) = 1 - 1/(witnesses + 1)",
            "Divine testimony: P(guilty | divine_testimony = True) = 0",
            "Bayesian update: P(innocent | evidence) = prior × L(witnesses)",
            "Revelation effect: RF = P_post - P_prior (change in innocence probability)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "if divine_testimony: guilt_probability = 0.0, innocence_probability = 1.0",
            "else: P(innocent) = prior_reputation * (1 - 1/(witnesses+1))",
            "bayesian_update = innocence_probability - prior_reputation",
            "revelation_effect = 1.0 - prior_innocence_estimate if divine_testimony else 0",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Bayesian reputation update given evidence and testimony.

        Parameters
        ----------
        inputs:
            prior_reputation : float — baseline reputation score [0, 1].
            witnesses        : int   — number of witnesses present.
            divine_testimony : bool  — whether divine revelation confirms innocence.

        Returns
        -------
        dict with keys:
            guilt_probability    : float — posterior probability of guilt.
            innocence_probability: float — posterior probability of innocence.
            bayesian_update      : float — change in innocence probability.
            revelation_effect    : float — magnitude of divine testimony impact.
        """
        prior_reputation: float = float(inputs.get("prior_reputation", 0.9))
        witnesses: int = max(0, int(inputs.get("witnesses", 0)))
        divine_testimony: bool = bool(inputs.get("divine_testimony", False))

        prior_reputation = max(0.0, min(1.0, prior_reputation))

        if divine_testimony:
            guilt_probability = 0.0
            innocence_probability = 1.0
            # Prior innocence estimate before revelation
            prior_innocence_estimate = prior_reputation * (1.0 - 1.0 / (witnesses + 1)) if witnesses > 0 else prior_reputation
            revelation_effect = 1.0 - prior_innocence_estimate
            bayesian_update = innocence_probability - prior_reputation
        else:
            # Without divine testimony, update via witnesses
            witness_factor = 1.0 - 1.0 / (witnesses + 1) if witnesses > 0 else 0.5
            innocence_probability = min(1.0, prior_reputation * (1.0 + witness_factor * 0.5))
            guilt_probability = 1.0 - innocence_probability
            bayesian_update = innocence_probability - prior_reputation
            revelation_effect = 0.0

        return {
            "guilt_probability": guilt_probability,
            "innocence_probability": innocence_probability,
            "bayesian_update": bayesian_update,
            "revelation_effect": revelation_effect,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_divine = self.compute({"prior_reputation": 0.8, "witnesses": 2, "divine_testimony": True})
        r_human = self.compute({"prior_reputation": 0.8, "witnesses": 3, "divine_testimony": False})

        # Check 1: divine testimony → guilt = 0
        checks.append({
            "name": "divine_clears_guilt",
            "passed": r_divine["guilt_probability"] == 0.0,
            "detail": "Divine testimony eliminates guilt probability",
        })

        # Check 2: divine testimony → innocence = 1
        checks.append({
            "name": "divine_full_innocence",
            "passed": r_divine["innocence_probability"] == 1.0,
            "detail": "Divine testimony establishes complete innocence",
        })

        # Check 3: probabilities sum to 1
        checks.append({
            "name": "probabilities_sum_one",
            "passed": abs(r_human["guilt_probability"] + r_human["innocence_probability"] - 1.0) < 1e-9,
            "detail": "Guilt and innocence probabilities sum to 1",
        })

        # Check 4: revelation effect positive with divine testimony
        checks.append({
            "name": "revelation_effect_positive",
            "passed": r_divine["revelation_effect"] > 0.0,
            "detail": "Divine revelation has a positive effect on establishing innocence",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os, re
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            src = getattr(self, 'islamic_source', '')
            m = re.search(r'(\d+):(\d+)', src)
            if m:
                verse_key = f"{m.group(1)}:{m.group(2)}"
                return {'asbab': cc.get_asbab(verse_key)}
            return {'asbab': {}}
        except Exception:
            return {}
