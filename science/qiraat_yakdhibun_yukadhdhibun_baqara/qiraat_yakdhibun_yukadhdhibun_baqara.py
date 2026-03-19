#!/usr/bin/env python3
"""QiraatYakdhibunYukadhdhibunBaqara: Active vs causative verb morphosemantic operator.

Surah Al-Baqara 2:10 has two canonical readings:
  - Hafs: يَكْذِبُونَ (yakdhibun) — Form I, active lying (they lie to themselves)
  - Warsh: يُكَذِّبُونَ (yukadhdhibun) — Form II, causative denial/rejection (they deny the Prophet)

Form I (yakdhibun) represents intransitive self-deception.
Form II (yukadhdhibun) represents causative/intensive rejection directed outward.
"""
from typing import Any, Dict, List, Optional


class QiraatYakdhibunYukadhdhibunBaqara:
    """Morphosemantic operator model for yakdhibun/yukadhdhibun in Al-Baqara 2:10.

    Islamic source: سورة البقرة:١٠ — يَكْذِبُونَ (حفص) vs يُكَذِّبُونَ (ورش) — النشر في القراءات العشر
    """

    model_id = "QSM-701"
    islamic_source = (
        "سورة البقرة:١٠ — يَكْذِبُونَ (حفص: يكذبون أنفسهم) vs يُكَذِّبُونَ (ورش: يكذّبون النبي) "
        "— النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Yakdhibun Yukadhdhibun Baqara"
        self.framework = "Active vs causative verb morphosemantic operator; Form I vs Form II"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Lambda calculus: Form I = lambda_x.lie(x, self)",
            "Lambda calculus: Form II = lambda_x.lambda_y.cause_reject(x, y)",
            "Causativity delta: 0 for Form I, 1 for Form II",
            "Theta grid: [Agent, Theme] for Form I; [Agent, Cause, Patient] for Form II",
            "Morphological derivation: Form II = Form I stem + gemination of middle radical",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "CAUSE(P) = lambda_x.lambda_s.lambda_e[CAUSE(s)(e) AND P(x)(e)]",
            "Delta_sem = ||v_active - v_causative||_L2",
            "Form_II(V) = intensify(V) + causativize(V)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute morphosemantic properties for Form I/II verb reading.

        Parameters
        ----------
        inputs:
            form   : str — "form_i" or "form_ii"
            subject: str — grammatical subject
            object : str — grammatical object (relevant for form_ii)

        Returns
        -------
        dict with keys:
            agent           : str — primary agent of the action
            patient         : str — recipient/patient of the action
            semantic_type   : str — "active_lying" or "causative_denial"
            causativity_delta: float — 0.0 for Form I, 1.0 for Form II
        """
        form: str = inputs.get("form", "form_i")
        subject: str = inputs.get("subject", "hypocrites")
        obj: str = inputs.get("object", "the_prophet")

        if form == "form_ii":
            agent = subject
            patient = obj
            semantic_type = "causative_denial"
            causativity_delta = 1.0
        else:  # form_i
            agent = subject
            patient = subject  # self-directed
            semantic_type = "active_lying"
            causativity_delta = 0.0

        return {
            "agent": agent,
            "patient": patient,
            "semantic_type": semantic_type,
            "causativity_delta": causativity_delta,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: Form I → active lying, causativity_delta = 0
        r1 = self.compute({"form": "form_i", "subject": "hypocrites", "object": "prophet"})
        checks.append({
            "name": "form_i_active",
            "passed": r1["semantic_type"] == "active_lying" and r1["causativity_delta"] == 0.0,
            "detail": "Form I produces active lying with zero causativity delta",
        })

        # Check 2: Form II → causative denial, causativity_delta = 1
        r2 = self.compute({"form": "form_ii", "subject": "hypocrites", "object": "prophet"})
        checks.append({
            "name": "form_ii_causative",
            "passed": r2["semantic_type"] == "causative_denial" and r2["causativity_delta"] == 1.0,
            "detail": "Form II produces causative denial with delta = 1.0",
        })

        # Check 3: Form I patient = self (subject)
        checks.append({
            "name": "form_i_self_directed",
            "passed": r1["patient"] == r1["agent"],
            "detail": "Form I action is self-directed (patient = agent)",
        })

        # Check 4: Form II patient ≠ agent
        checks.append({
            "name": "form_ii_other_directed",
            "passed": r2["patient"] != r2["agent"],
            "detail": "Form II action is directed at an external patient",
        })

        # Check 5: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "البقرة" in self.islamic_source,
            "detail": "Islamic source references Al-Baqara",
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
