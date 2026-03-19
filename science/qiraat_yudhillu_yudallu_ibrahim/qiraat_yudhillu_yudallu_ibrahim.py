#!/usr/bin/env python3
"""QiraatYudhilluYudhalluIbrahim: Active vs intransitive theta role assignment.

Surah Ibrahim 14:4 has two readings:
  - Yudhill causative (يُضِلُّ): Allah is direct causal agent of misguidance
  - Yadhill intransitive (يَضِلُّ): misguidance occurs as an event (by divine will, without explicit agent)

The distinction maps onto different causation strengths and theological framings
of the divine-human relationship in matters of guidance and misguidance.
"""
from typing import Any, Dict, List, Optional


class QiraatYudhilluYudhalluIbrahim:
    """Theta role assignment model for yudhill/yadhill in Surah Ibrahim 14:4.

    Islamic source: سورة إبراهيم:٤ — يُضِلُّ مَن يَشَاءُ vs يَضِلُّ مَن يَشَاءُ
    — النشر في القراءات العشر
    """

    model_id = "QSM-705"
    islamic_source = (
        "سورة إبراهيم:٤ — يُضِلُّ مَن يَشَاءُ (فاعل: الله يضل من يشاء) vs يَضِلُّ مَن يَشَاءُ "
        "(لازم: الضلال يقع بمشيئته) — النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Yudhillu Yudallu Ibrahim"
        self.framework = "Active vs passive-intransitive theta role assignment; agentive vs spontaneous event"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Theta grid: causative [Agent=Allah, Theme=x] vs intransitive [Theme=x]",
            "Event semantics: causative e = CAUSE(Allah, e') vs spontaneous e' alone",
            "Causation strength: direct=1.0, permitted/spontaneous=0.7",
            "Neo-Davidsonian: lambda_e[Agent(Allah,e) AND misguide(e,x)] vs lambda_e[go_astray(e,x)]",
            "Theological implication scales with causation_strength",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "lambda_x.misguide(Allah,x) vs lambda_x.go_astray(x)",
            "Causation(direct) > Causation(permitted)",
            "Agent_grid: [Agent=Allah, Theme=x] vs [Theme=x, no Agent]",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute theta role and causation properties.

        Parameters
        ----------
        inputs:
            reading          : str — "yudhill_causative" or "yadhill_intransitive"
            theological_frame: str — framing context (e.g. "ash'ari", "mu'tazili")

        Returns
        -------
        dict with keys:
            agent                 : str   — primary agent (or "none" for intransitive)
            event_type            : str   — "causative" or "spontaneous"
            causation_strength    : float — degree of direct causation [0, 1]
            theological_implication: str  — brief theological note
        """
        reading: str = inputs.get("reading", "yudhill_causative")
        theological_frame: str = inputs.get("theological_frame", "general")

        if reading == "yudhill_causative":
            agent = "Allah"
            event_type = "causative"
            causation_strength = 1.0
            theological_implication = "direct_divine_agency_misguides_whom_He_wills"
        else:  # yadhill_intransitive
            agent = "none"
            event_type = "spontaneous"
            causation_strength = 0.7
            theological_implication = "misguidance_occurs_by_divine_will_without_explicit_agent"

        return {
            "agent": agent,
            "event_type": event_type,
            "causation_strength": causation_strength,
            "theological_implication": theological_implication,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_caus = self.compute({"reading": "yudhill_causative"})
        r_intr = self.compute({"reading": "yadhill_intransitive"})

        # Check 1: causative has Allah as agent
        checks.append({
            "name": "causative_agent",
            "passed": r_caus["agent"] == "Allah" and r_caus["event_type"] == "causative",
            "detail": "Causative reading assigns Allah as direct agent",
        })

        # Check 2: intransitive has no agent
        checks.append({
            "name": "intransitive_no_agent",
            "passed": r_intr["agent"] == "none" and r_intr["event_type"] == "spontaneous",
            "detail": "Intransitive reading has no explicit agent",
        })

        # Check 3: causative strength > intransitive
        checks.append({
            "name": "causation_ordering",
            "passed": r_caus["causation_strength"] > r_intr["causation_strength"],
            "detail": "Causative reading has higher causation strength",
        })

        # Check 4: strength in [0, 1]
        checks.append({
            "name": "strength_bounded",
            "passed": 0.0 <= r_caus["causation_strength"] <= 1.0,
            "detail": "Causation strength is bounded in [0, 1]",
        })

        # Check 5: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "إبراهيم" in self.islamic_source,
            "detail": "Islamic source references Surah Ibrahim",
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
