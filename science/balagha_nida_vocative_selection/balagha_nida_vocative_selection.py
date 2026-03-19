#!/usr/bin/env python3
"""BalaghaNidaVocativeSelection: Addressee selection via vocative particles.

Nida (النداء) is the vocative call in Arabic — particles like ya, ayyuha, ay
combined with noun phrase type determine rhetorical function. The Quranic pattern
'ya ayyuha alladhina amanu' (legislative address) targets the whole believing
community with maximum urgency.
"""
from typing import Any, Dict, List, Optional


class BalaghaNidaVocativeSelection:
    """Addressee-selection model for Arabic nida (vocative) rhetoric.

    Islamic source: النداء وأغراضه البلاغية — يا أيها الذين آمنوا —
    الإيضاح للقزويني
    """

    model_id = "QSM-791"
    islamic_source = (
        "النداء وأغراضه البلاغية — يا أيها الذين آمنوا — "
        "الإيضاح للقزويني"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Nida Vocative Selection"
        self.framework = (
            "Addressee selection theory: vocative particle + noun phrase type → "
            "rhetorical function"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Particle–addressee matrix: (ya|ayyuha|ay) × (near|far|generic|specific)",
            "Distance implied: near=0.1, far=0.9, generic=0.5, specific=0.3",
            "Respect level: specific_honorific=1.0, generic_class=0.7, intimate=0.5",
            "Urgency: legislative=1.0, warning=0.9, intimate=0.7, factual=0.5",
            "Rhetorical function: determined by (particle, addressee_type) pair",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "distance_implied: near=0.1, far=0.9, generic=0.5, specific=0.3",
            "ayyuha+generic: legislative_address, urgency=1.0",
            "ya+near: direct_intimate_call, urgency=0.7",
            "ya+far: emphatic_distance_call, urgency=0.8",
        ]

    _FUNCTION_MAP = {
        ("ya", "near"): ("direct_intimate_call", 0.1, 0.5, 0.7),
        ("ya", "far"): ("emphatic_distance_call", 0.9, 0.6, 0.8),
        ("ya", "generic"): ("general_address", 0.5, 0.7, 0.85),
        ("ya", "specific"): ("personal_direct_address", 0.3, 0.8, 0.8),
        ("ayyuha", "near"): ("formal_near_address", 0.15, 0.75, 0.85),
        ("ayyuha", "far"): ("formal_distant_address", 0.9, 0.8, 0.9),
        ("ayyuha", "generic"): ("legislative_address", 0.5, 0.9, 1.0),
        ("ayyuha", "specific"): ("formal_specific_address", 0.3, 0.95, 0.9),
        ("ay", "near"): ("terse_near_call", 0.1, 0.4, 0.6),
        ("ay", "far"): ("terse_distant_call", 0.9, 0.4, 0.65),
        ("ay", "generic"): ("terse_general_call", 0.5, 0.5, 0.7),
        ("ay", "specific"): ("terse_specific_call", 0.3, 0.5, 0.7),
    }

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute nida vocative selection metrics.

        Parameters
        ----------
        inputs:
            particle       : str — "ya"|"ayyuha"|"ay".
            addressee_type : str — "near"|"far"|"generic"|"specific".
            emotional_tone : str — contextual emotional register.

        Returns
        -------
        dict with keys:
            rhetorical_function: str — pragmatic function label.
            distance_implied   : float — implied spatial/social distance [0,1].
            respect_level      : float — formality/respect [0,1].
            urgency            : float — urgency of the call [0,1].
        """
        particle: str = inputs.get("particle", "ayyuha")
        addressee_type: str = inputs.get("addressee_type", "generic")
        emotional_tone: str = inputs.get("emotional_tone", "neutral")

        if particle not in ("ya", "ayyuha", "ay"):
            particle = "ya"
        if addressee_type not in ("near", "far", "generic", "specific"):
            addressee_type = "generic"

        key = (particle, addressee_type)
        func, distance, respect, urgency = self._FUNCTION_MAP.get(
            key, ("general_address", 0.5, 0.6, 0.7)
        )

        return {
            "rhetorical_function": func,
            "distance_implied": distance,
            "respect_level": respect,
            "urgency": urgency,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: ayyuha+generic → legislative_address, urgency=1.0
        r_leg = self.compute({"particle": "ayyuha", "addressee_type": "generic"})
        checks.append({
            "name": "legislative_address_urgency",
            "passed": r_leg["rhetorical_function"] == "legislative_address"
                      and r_leg["urgency"] == 1.0,
            "detail": "ayyuha+generic gives legislative address with max urgency",
        })

        # Check 2: ya+near → short distance
        r_near = self.compute({"particle": "ya", "addressee_type": "near"})
        checks.append({
            "name": "near_small_distance",
            "passed": r_near["distance_implied"] < 0.5,
            "detail": "Near addressee implies small distance",
        })

        # Check 3: ya+far → large distance
        r_far = self.compute({"particle": "ya", "addressee_type": "far"})
        checks.append({
            "name": "far_large_distance",
            "passed": r_far["distance_implied"] > 0.5,
            "detail": "Far addressee implies large distance",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "النداء" in self.islamic_source,
            "detail": "Classical source is declared",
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
