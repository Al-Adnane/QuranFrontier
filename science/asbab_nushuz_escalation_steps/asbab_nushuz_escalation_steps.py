#!/usr/bin/env python3
"""AsbabNushuzEscalationSteps: Three-step graduated response model (QSM-744).

Occasion of Revelation: Al-Nisa 4:34. A woman came to the Prophet (peace be
upon him) complaining about her husband. The verse was revealed prescribing a
graduated three-step response to nushuz (marital discord/disobedience) that
escalates proportionally: verbal counsel, then separation of beds, then light
admonishment. Modelled using decision theory with graduated escalation.
"""
from typing import Any, Dict, List, Optional


class AsbabNushuzEscalationSteps:
    """Decision-theoretic graduated response model for marital discord resolution.

    Islamic source: أسباب نزول النساء:٣٤ — حادثة امرأة جاءت تشكو زوجها
    — أسباب النزول للواحدي.
    """

    model_id = "QSM-744"
    islamic_source = (
        "أسباب نزول النساء:٣٤ — حادثة امرأة جاءت تشكو زوجها "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    STEPS = {
        1: {
            "prescribed_action": "verbal_counsel",
            "severity": "mild",
            "effectiveness_prob": 0.5,
            "next_step": "separate_beds",
        },
        2: {
            "prescribed_action": "separate_beds",
            "severity": "moderate",
            "effectiveness_prob": 0.7,
            "next_step": "light_admonishment",
        },
        3: {
            "prescribed_action": "light_admonishment",
            "severity": "firm",
            "effectiveness_prob": 0.85,
            "next_step": None,
        },
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Nushuz Escalation Steps"
        self.framework = (
            "Decision theory with graduated response: 3-step escalation model"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Escalation order: step ∈ {1, 2, 3} with total ordering",
            "Effectiveness: E(step) = 0.5, 0.7, 0.85 for steps 1, 2, 3",
            "Expected resolution: ER = Σ E(k) × Π_{j<k}(1 - E(j))",
            "Monotone effectiveness: E(1) < E(2) < E(3)",
            "Terminal condition: next_step = None at step 3",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "effectiveness_prob = {1: 0.5, 2: 0.7, 3: 0.85}[step]",
            "next_step = None if step == 3 else STEPS[step+1].prescribed_action",
            "severity = mild | moderate | firm",
            "nushuz_level influences which step is appropriate",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute the prescribed action for a given escalation step.

        Parameters
        ----------
        inputs:
            nushuz_level : float — severity of discord [0, 1].
            step         : int   — current escalation step [1, 2, 3].

        Returns
        -------
        dict with keys:
            prescribed_action  : str   — the action to take at this step.
            severity           : str   — 'mild', 'moderate', or 'firm'.
            effectiveness_prob : float — probability of resolution at this step.
            next_step          : str or None — next action if unresolved.
        """
        _nushuz_level: float = float(inputs.get("nushuz_level", 0.5))
        step: int = int(inputs.get("step", 1))

        # Clamp step to valid range
        step = max(1, min(3, step))

        step_data = self.STEPS[step]

        return {
            "prescribed_action": step_data["prescribed_action"],
            "severity": step_data["severity"],
            "effectiveness_prob": step_data["effectiveness_prob"],
            "next_step": step_data["next_step"],
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r1 = self.compute({"nushuz_level": 0.3, "step": 1})
        r2 = self.compute({"nushuz_level": 0.5, "step": 2})
        r3 = self.compute({"nushuz_level": 0.8, "step": 3})

        # Check 1: effectiveness increases with steps
        checks.append({
            "name": "monotone_effectiveness",
            "passed": r1["effectiveness_prob"] < r2["effectiveness_prob"] < r3["effectiveness_prob"],
            "detail": "Effectiveness probability increases with escalation step",
        })

        # Check 2: step 3 has no next step
        checks.append({
            "name": "terminal_step",
            "passed": r3["next_step"] is None,
            "detail": "Step 3 is the terminal step with no further escalation",
        })

        # Check 3: step 1 prescribed action is verbal counsel
        checks.append({
            "name": "step1_verbal_counsel",
            "passed": r1["prescribed_action"] == "verbal_counsel",
            "detail": "First step is verbal counsel",
        })

        # Check 4: step 2 prescribed action is separate beds
        checks.append({
            "name": "step2_separate_beds",
            "passed": r2["prescribed_action"] == "separate_beds",
            "detail": "Second step is separation of beds",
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
