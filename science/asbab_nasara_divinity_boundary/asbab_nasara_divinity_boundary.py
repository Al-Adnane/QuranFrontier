#!/usr/bin/env python3
"""AsbabNasaraDivinityBoundary: Theological boundary constraint model (QSM-745).

Occasion of Revelation: Al-Nisa 4:171. The delegation from Najran debated
the nature of Jesus (peace be upon him). The verse established the boundary
of praise permissible for prophets while preserving monotheism (tawhid).
Modelled as a constraint satisfaction problem where tawhid defines the upper
bound on praise and the ghuluw (excessiveness) index measures violation.
"""
from typing import Any, Dict, List, Optional


class AsbabNasaraDivinityBoundary:
    """Theological boundary constraint for praising Jesus (Isa) within tawhid.

    Islamic source: أسباب نزول النساء:١٧١ — وفد نجران والنقاش حول عيسى
    عليه السلام — أسباب النزول للواحدي.
    """

    model_id = "QSM-745"
    islamic_source = (
        "أسباب نزول النساء:١٧١ — وفد نجران والنقاش حول عيسى عليه السلام "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    REFERENT_ATTRIBUTIONS = {
        "prophet": "Messenger of Allah and Word cast to Mary",
        "word_of_God": "Spirit from Allah, born of a virgin",
        "divine": "Part of divine essence (rejected by Islam)",
    }

    TAWHID_THRESHOLD = 0.95

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Nasara Divinity Boundary"
        self.framework = (
            "Theological boundary conditions: monotheism as constraint satisfaction"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Praise space: [0, 1] parameterised by human → divine attribution",
            "Tawhid constraint: P(referent = divine) = 0 (strict monotheism)",
            "Ghuluw index: G = max(0, praise_level - 0.95) × 20",
            "Boundary condition: within_bounds = (praise_level ≤ 0.95) and (referent ≠ divine)",
            "Tawhid violation: TV = 1.0 if referent = divine else praise_level × 0.1",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "within_bounds = praise_level <= 0.95 and referent != 'divine'",
            "tawhid_violation = 1.0 if referent == 'divine' else 0.0",
            "ghuluw_index = max(0, praise_level - 0.95) * 20",
            "correct_attribution = REFERENT_ATTRIBUTIONS[referent]",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute theological boundary metrics.

        Parameters
        ----------
        inputs:
            praise_level : float — level of praise/exaltation [0, 1].
            referent     : str   — 'prophet', 'word_of_God', or 'divine'.

        Returns
        -------
        dict with keys:
            within_bounds       : bool  — True if praise respects tawhid.
            tawhid_violation    : float — 0.0 (compliant) to 1.0 (full violation).
            correct_attribution : str   — proper Islamic description.
            ghuluw_index        : float — excess beyond permissible boundary.
        """
        praise_level: float = float(inputs.get("praise_level", 0.7))
        referent: str = str(inputs.get("referent", "prophet"))

        praise_level = max(0.0, min(1.0, praise_level))

        if referent not in self.REFERENT_ATTRIBUTIONS:
            referent = "prophet"

        within_bounds = (referent != "divine") and (praise_level <= self.TAWHID_THRESHOLD)
        tawhid_violation = 1.0 if referent == "divine" else 0.0
        ghuluw_index = max(0.0, praise_level - self.TAWHID_THRESHOLD) * 20.0
        correct_attribution = self.REFERENT_ATTRIBUTIONS[referent]

        return {
            "within_bounds": within_bounds,
            "tawhid_violation": tawhid_violation,
            "correct_attribution": correct_attribution,
            "ghuluw_index": ghuluw_index,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_prophet = self.compute({"praise_level": 0.8, "referent": "prophet"})
        r_divine = self.compute({"praise_level": 1.0, "referent": "divine"})
        r_boundary = self.compute({"praise_level": 0.96, "referent": "prophet"})

        # Check 1: prophet within bounds at moderate praise
        checks.append({
            "name": "prophet_within_bounds",
            "passed": r_prophet["within_bounds"] is True,
            "detail": "Praising prophet within bounds respects tawhid",
        })

        # Check 2: divine attribution violates tawhid
        checks.append({
            "name": "divine_violates_tawhid",
            "passed": r_divine["tawhid_violation"] == 1.0 and r_divine["within_bounds"] is False,
            "detail": "Divine attribution is a full tawhid violation",
        })

        # Check 3: ghuluw_index positive when praise exceeds threshold
        checks.append({
            "name": "ghuluw_positive",
            "passed": r_boundary["ghuluw_index"] > 0.0,
            "detail": "Ghuluw index is positive when praise exceeds 0.95",
        })

        # Check 4: correct_attribution is a non-empty string
        checks.append({
            "name": "attribution_present",
            "passed": isinstance(r_prophet["correct_attribution"], str) and len(r_prophet["correct_attribution"]) > 0,
            "detail": "Correct attribution is provided",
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
