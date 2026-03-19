#!/usr/bin/env python3
"""MorphoFormIVExternalCausative: Form IV (أَفْعَلَ) as external causation operator.

Form IV prefixes a hamza to the triconsonantal root, adding external causality or
initiating entry into a state. The operator is:
Caus_ext(V) = lambda_agent.lambda_theme.CAUSE(agent, V(theme)).
Three subtypes: external causation, entry-into (inchoative), and attribution.
"""
from typing import Any, Dict, List, Optional


class MorphoFormIVExternalCausative:
    """Form IV afala modelled as external causation lambda operator.

    Islamic source: باب الإفعال (أَفْعَلَ) — سيبويه: للتعدية والنقل والدخول
    في الشيء — المقتضب للمبرد
    """

    model_id = "QSM-763"
    islamic_source = (
        "باب الإفعال (أَفْعَلَ) — سيبويه: للتعدية والنقل والدخول في الشيء — "
        "المقتضب للمبرد"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    _CAUSE_TYPES = {"external", "entry_into", "attribution"}

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Form IV External Causative"
        self.framework = (
            "External causation operator: "
            "Caus_ext(V) = lambda_agent.lambda_theme.CAUSE(agent,V(theme))"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Caus_ext(V) = λ_agent.λ_theme.CAUSE(agent, V(theme))",
            "External causation: agent causes theme to undergo V",
            "Entry-into (inchoative): adkhala = cause to enter",
            "Attribution: akrama = honor/attribute honor to someone",
            "Transitivity added: arity increases by +1",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "F_IV(V) = λa.λt.CAUSE_EXT(a, V(t))",
            "transitivity_added = True",
            "cause_type ∈ {external, entry_into, attribution}",
            "agent_role = 'external_causer'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Apply Form IV external causative operator.

        Parameters
        ----------
        inputs:
            form_i_meaning   : str — base Form I meaning.
            causative_agent  : str — external agent causing the action.
            theme            : str — entity undergoing the caused action.

        Returns
        -------
        dict with keys:
            form_iv_meaning      : str  — derived causative meaning.
            cause_type           : str  — 'external' | 'entry_into' | 'attribution'.
            transitivity_added   : bool — always True for Form IV.
            agent_role           : str  — role description of the causing agent.
        """
        form_i_meaning: str = inputs.get("form_i_meaning", "enter")
        causative_agent: str = inputs.get("causative_agent", "agent")
        theme: str = inputs.get("theme", "theme")

        # Determine cause_type heuristically from form_i_meaning
        entry_verbs = {"enter", "go in", "come in", "arrive"}
        attribution_verbs = {"honor", "dignify", "beautify", "glory"}

        if form_i_meaning.lower() in entry_verbs:
            cause_type = "entry_into"
        elif form_i_meaning.lower() in attribution_verbs:
            cause_type = "attribution"
        else:
            cause_type = "external"

        form_iv_meaning = (
            f"{causative_agent} causes {theme} to {form_i_meaning} "
            f"[{cause_type}]"
        )

        return {
            "form_iv_meaning": form_iv_meaning,
            "cause_type": cause_type,
            "transitivity_added": True,
            "agent_role": "external_causer",
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"form_i_meaning": "enter", "causative_agent": "guard", "theme": "child"})
        checks.append({
            "name": "entry_into_type",
            "passed": r1["cause_type"] == "entry_into",
            "detail": "enter verb yields entry_into causation type",
        })

        checks.append({
            "name": "transitivity_added",
            "passed": r1["transitivity_added"] is True,
            "detail": "Form IV always adds transitivity",
        })

        r2 = self.compute({"form_i_meaning": "honor", "causative_agent": "king", "theme": "guest"})
        checks.append({
            "name": "attribution_type",
            "passed": r2["cause_type"] == "attribution",
            "detail": "honor verb yields attribution type",
        })

        r3 = self.compute({"form_i_meaning": "learn", "causative_agent": "teacher", "theme": "student"})
        checks.append({
            "name": "external_type_default",
            "passed": r3["cause_type"] == "external",
            "detail": "Default yields external causation",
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
