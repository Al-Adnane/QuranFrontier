#!/usr/bin/env python3
"""MorphoFormVIIPassiveSpontaneous: Form VII (انْفَعَلَ) as spontaneous/passive event.

Form VII suppresses the external agent and focuses on the result state. It encodes
either spontaneous internal causation (inkasar = the thing broke on its own) or
suppressed external causation (the passive/anti-causative reading). No external agent
appears in the argument structure.
"""
from typing import Any, Dict, List, Optional


class MorphoFormVIIPassiveSpontaneous:
    """Form VII infa'ala modelled as spontaneous/passive event without agent.

    Islamic source: باب الانفعال (انْفَعَلَ) — سيبويه: للمطاوعة، حدوث الفعل
    تلقائياً — شرح الكافية للرضي
    """

    model_id = "QSM-766"
    islamic_source = (
        "باب الانفعال (انْفَعَلَ) — سيبويه: للمطاوعة، حدوث الفعل تلقائياً — "
        "شرح الكافية للرضي"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Form VII Passive Spontaneous"
        self.framework = (
            "Spontaneous/passive event: no external agent; result-state focus"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Anti-causative: F_VII(V) = λx.BECOME(V_result(x))",
            "Agent suppression: ∄ agent in surface argument structure",
            "Spontaneous: internal causation source",
            "Passive: suppressed external causation",
            "inkasar (broke-VII) vs kasar (broke-I-trans)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "F_VII(V_trans) = λ_theme.BECOME(V_result(theme))",
            "agent_suppressed = True always",
            "causation_source = 'internal' if spontaneous else 'suppressed_external'",
            "event_type = 'spontaneous' | 'anti-causative'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Apply Form VII spontaneous/passive functor.

        Parameters
        ----------
        inputs:
            form_i_transitive : str  — transitive Form I verb.
            trigger           : str  — what triggered the event.
            spontaneous       : bool — True for internal causation.

        Returns
        -------
        dict with keys:
            form_vii_meaning    : str  — intransitive/spontaneous meaning.
            agent_suppressed    : bool — always True.
            event_type          : str  — 'spontaneous' | 'anti-causative'.
            causation_source    : str  — 'internal' | 'suppressed_external'.
        """
        form_i_transitive: str = inputs.get("form_i_transitive", "break")
        trigger: str = inputs.get("trigger", "unknown force")
        spontaneous: bool = bool(inputs.get("spontaneous", True))

        agent_suppressed = True

        if spontaneous:
            event_type = "spontaneous"
            causation_source = "internal"
            form_vii_meaning = f"{form_i_transitive} spontaneously (no agent)"
        else:
            event_type = "anti-causative"
            causation_source = "suppressed_external"
            form_vii_meaning = f"get {form_i_transitive}ed (agent suppressed)"

        return {
            "form_vii_meaning": form_vii_meaning,
            "agent_suppressed": agent_suppressed,
            "event_type": event_type,
            "causation_source": causation_source,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"form_i_transitive": "break", "trigger": "heat", "spontaneous": True})
        checks.append({
            "name": "agent_always_suppressed",
            "passed": r1["agent_suppressed"] is True,
            "detail": "Form VII always suppresses agent",
        })

        checks.append({
            "name": "spontaneous_internal",
            "passed": r1["causation_source"] == "internal",
            "detail": "spontaneous=True yields internal causation",
        })

        r2 = self.compute({"form_i_transitive": "open", "trigger": "someone", "spontaneous": False})
        checks.append({
            "name": "passive_suppressed_external",
            "passed": r2["causation_source"] == "suppressed_external",
            "detail": "spontaneous=False yields suppressed_external causation",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "سيبويه" in self.islamic_source,
            "detail": "Sibawayhi grounding declared",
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
