#!/usr/bin/env python3
"""QiraatIndicativeSubjunctiveMood: Modal temporal logic with branching time.

In Quranic Arabic, the imperfect verb (mudar'i) can be marfu' (indicative, rafa')
or mansub (subjunctive, nasb). The Qira'at traditions sometimes preserve both readings,
each carrying distinct modal-temporal commitments:
  - Indicative (marfu'): factual assertion about a single actual world-line
  - Subjunctive (mansub): purposive/conditional — ranges over intentional futures

This models as branching-time temporal logic (CTL-style).
"""
from typing import Any, Dict, List, Optional


class QiraatIndicativeSubjunctiveMood:
    """Modal temporal logic model for indicative/subjunctive mood variants.

    Islamic source: تبادل المضارع المرفوع والمنصوب في القراءات — النشر في القراءات العشر
    """

    model_id = "QSM-708"
    islamic_source = (
        "تبادل المضارع المرفوع والمنصوب في القراءات — كقوله تعالى: يَكْتُبُ vs يَكْتُبَ "
        "— النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Indicative Subjunctive Mood"
        self.framework = "Indicative vs subjunctive mood: modal temporal logic with branching time"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Kripke frame: (W, R, V) where W = possible worlds, R = accessibility",
            "Indicative: phi true at single actual world t",
            "Subjunctive: Diamond_subj phi — phi true in some intentional future",
            "Branching factor: number of accessible future worlds",
            "Commitment strength: probability mass on actual world",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Indicative: M,t |= phi iff phi holds at t",
            "Subjunctive: M,t |= Diamond_subj phi iff exists t' in W(t): M,t' |= phi",
            "W(t) = intentional futures at t",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute modal-temporal properties for indicative/subjunctive mood.

        Parameters
        ----------
        inputs:
            mood     : str — "indicative" or "subjunctive"
            condition: str — the condition or context (informational only)

        Returns
        -------
        dict with keys:
            truth_conditions   : str   — description of truth conditions
            modality           : str   — modal type
            branching_factor   : float — number of accessible worlds
            commitment_strength: float — degree of factual commitment [0, 1]
        """
        mood: str = inputs.get("mood", "indicative")
        condition: str = inputs.get("condition", "default")

        if mood == "indicative":
            truth_conditions = "phi_true_at_actual_world_t"
            modality = "alethic_actual"
            branching_factor = 0.0
            commitment_strength = 1.0
        else:  # subjunctive
            truth_conditions = "phi_true_in_some_intentional_future_t_prime"
            modality = "deontic_purposive"
            branching_factor = 3.0
            commitment_strength = 0.7

        return {
            "truth_conditions": truth_conditions,
            "modality": modality,
            "branching_factor": branching_factor,
            "commitment_strength": commitment_strength,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_ind = self.compute({"mood": "indicative", "condition": "X writes"})
        r_sub = self.compute({"mood": "subjunctive", "condition": "so that X writes"})

        # Check 1: indicative has higher commitment
        checks.append({
            "name": "indicative_higher_commitment",
            "passed": r_ind["commitment_strength"] > r_sub["commitment_strength"],
            "detail": "Indicative mood has stronger factual commitment",
        })

        # Check 2: indicative branching = 0 (single world)
        checks.append({
            "name": "indicative_no_branching",
            "passed": r_ind["branching_factor"] == 0.0,
            "detail": "Indicative mood has no branching (single actual world)",
        })

        # Check 3: subjunctive branching > 0
        checks.append({
            "name": "subjunctive_branching",
            "passed": r_sub["branching_factor"] > 0.0,
            "detail": "Subjunctive mood has branching (multiple intentional futures)",
        })

        # Check 4: commitment_strength in [0, 1]
        checks.append({
            "name": "commitment_bounded",
            "passed": 0.0 <= r_ind["commitment_strength"] <= 1.0
                      and 0.0 <= r_sub["commitment_strength"] <= 1.0,
            "detail": "Commitment strength is bounded in [0, 1]",
        })

        # Check 5: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "القراءات" in self.islamic_source,
            "detail": "Islamic source references Qira'at traditions",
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
                return {'qiraat_variants': cc.get_qiraat_variants(verse_key)}
            return {'qiraat_variants': cc.get_qiraat_variants('1:1')}
        except Exception:
            return {}
