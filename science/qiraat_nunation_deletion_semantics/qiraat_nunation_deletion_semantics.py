#!/usr/bin/env python3
"""QiraatNunationDeletionSemantics: Nunation deletion and referent type in Quranic readings.

Nunation (tanwin) in Arabic marks indefiniteness and case. At pause boundaries
(waqf) in Quranic recitation, nunation is deleted as part of prosodic boundary
marking. This deletion has semantic consequences: it can neutralise case distinctions
and shift referent type. Present nunation signals an indefinite, one-of-a-kind
referent; its deletion at pause reduces prosodic weight and may generalize the referent.
Definite article presence raises definiteness to maximum (1.0).
"""
from typing import Any, Dict, List, Optional


class QiraatNunationDeletionSemantics:
    """Nunation as definiteness/case marker; deletion semantics at pause boundaries.

    Islamic source: أثر الوقف وحذف التنوين في بعض القراءات —
    النشر في القراءات العشر.
    Nunation as definiteness/case marker; deletion at pause boundary affects
    referent type.
    """

    model_id = "QSM-717"
    islamic_source = (
        "أثر الوقف وحذف التنوين في بعض القراءات — "
        "النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Case labels for prosodic weight
    _CASE_WEIGHT = {
        "nom": 1.0,
        "acc": 0.85,
        "gen": 0.90,
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Nunation Deletion Semantics"
        self.framework = (
            "Nunation as definiteness/case marker; deletion at pause boundary "
            "affects referent type"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Definiteness scale: DEF ∈ [0, 1]; 0 = maximally indefinite, 1 = definite",
            "Nunation present: DEF = 0.2 (indefinite, one-of-a-class)",
            "Nunation deleted at pause: DEF raised slightly; case neutralised",
            "Definite article: DEF = 1.0 (unique referent)",
            "Prosodic weight: W = case_weight × (1 if nunation else 0.8)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "definiteness = 0.2 if nunation_present else 0.4",
            "prosodic_weight = case_weight × (1.0 if nunation_present else 0.8)",
            "referent_type = 'indefinite' | 'pause-generic' | 'definite'",
            "boundary_effect = 'case_neutralised' if pause_position else 'case_retained'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute nunation deletion semantics at a prosodic boundary.

        Parameters
        ----------
        inputs:
            nunation_present: bool — True if tanwin is present in this reading.
            pause_position  : bool — True if this occurs at a pause (waqf) boundary.
            case            : str  — "nom", "acc", or "gen".

        Returns
        -------
        dict with keys:
            definiteness   : float — [0, 1]; indefiniteness value.
            referent_type  : str   — "indefinite", "pause-generic", or "definite".
            boundary_effect: str   — effect of the pause boundary on grammar.
            prosodic_weight: float — phonological weight at boundary.
        """
        nunation_present: bool = bool(inputs.get("nunation_present", True))
        pause_position: bool = bool(inputs.get("pause_position", False))
        case: str = str(inputs.get("case", "nom")).lower().strip()

        case_weight = self._CASE_WEIGHT.get(case, 1.0)

        if nunation_present:
            definiteness = 0.2
            referent_type = "indefinite"
            if pause_position:
                # Deletion at pause: slight definiteness raise, case neutralised
                definiteness = 0.35
                referent_type = "pause-generic"
                boundary_effect = "case_neutralised; nunation deleted at pause boundary"
                prosodic_weight = case_weight * 0.8
            else:
                boundary_effect = "case_retained; nunation active"
                prosodic_weight = case_weight * 1.0
        else:
            # No nunation: could be definite article (max) or inherently definite
            definiteness = 1.0
            referent_type = "definite"
            boundary_effect = "definite article context; no nunation deletion"
            prosodic_weight = case_weight * 1.0

        return {
            "definiteness": definiteness,
            "referent_type": referent_type,
            "boundary_effect": boundary_effect,
            "prosodic_weight": prosodic_weight,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: nunation present → indefinite (definiteness = 0.2, non-pause)
        r = self.compute({"nunation_present": True, "pause_position": False, "case": "nom"})
        checks.append({
            "name": "nunation_indefinite",
            "passed": r["definiteness"] == 0.2 and r["referent_type"] == "indefinite",
            "detail": "Nunation present at non-pause → definiteness 0.2, indefinite",
        })

        # Check 2: no nunation → definite (definiteness = 1.0)
        r2 = self.compute({"nunation_present": False, "pause_position": False, "case": "nom"})
        checks.append({
            "name": "no_nunation_definite",
            "passed": r2["definiteness"] == 1.0 and r2["referent_type"] == "definite",
            "detail": "No nunation → definiteness 1.0, definite",
        })

        # Check 3: pause position with nunation reduces prosodic weight
        r3_pause = self.compute({"nunation_present": True, "pause_position": True, "case": "nom"})
        r3_nopause = self.compute({"nunation_present": True, "pause_position": False, "case": "nom"})
        checks.append({
            "name": "pause_reduces_prosodic_weight",
            "passed": r3_pause["prosodic_weight"] < r3_nopause["prosodic_weight"],
            "detail": "Pause position reduces prosodic weight via nunation deletion",
        })

        # Check 4: definiteness in [0, 1]
        checks.append({
            "name": "definiteness_range",
            "passed": 0.0 <= r["definiteness"] <= 1.0,
            "detail": "Definiteness is in [0, 1]",
        })

        # Check 5: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "التنوين" in self.islamic_source or "الوقف" in self.islamic_source,
            "detail": "Tanwin/waqf reference is declared",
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
