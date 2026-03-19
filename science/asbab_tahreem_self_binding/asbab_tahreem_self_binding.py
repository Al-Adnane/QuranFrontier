#!/usr/bin/env python3
"""AsbabTahreemSelfBinding: Commitment device theory model (QSM-752).

Occasion of Revelation: Al-Tahrim 66:1. The Prophet (peace be upon him)
voluntarily prohibited something lawful for himself (honey or Maria, may Allah
be pleased with her) to please his wives. The verse was revealed correcting
this self-imposed restriction and requiring expiation. Modelled as a commitment
device theory problem where self-imposed restrictions require divine ratification.
"""
from typing import Any, Dict, List, Optional


class AsbabTahreemSelfBinding:
    """Commitment device model for voluntary self-restriction in Islamic law.

    Islamic source: أسباب نزول التحريم:١ — تحريم النبي ﷺ العسل أو ماريا على
    نفسه — أسباب النزول للواحدي.
    """

    model_id = "QSM-752"
    islamic_source = (
        "أسباب نزول التحريم:١ — تحريم النبي ﷺ العسل أو ماريا على نفسه "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Tahreem Self Binding"
        self.framework = (
            "Commitment device theory: voluntary self-restriction as subgame perfect equilibrium"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Vow space: V = {valid, invalid_if_haram, requires_kaffarah}",
            "Divine correction operator: D: V_invalid → V_lifted + kaffarah",
            "Subgame perfect equilibrium: self-imposed haram restriction is not binding",
            "Kaffarah obligation: K = {feed_10_poor, clothe_10, free_slave, fast_3_days}",
            "Restriction validity: valid only if not overriding Allah's permissions",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "vow_validity = 'invalid_if_haram' if self_imposed_restriction else 'valid'",
            "kaffarah_required = self_imposed_restriction and not divine_correction_permits",
            "restriction_lifted = divine_correction",
            "divine_override = divine_correction (same as restriction_lifted)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute the ruling on a self-imposed restriction.

        Parameters
        ----------
        inputs:
            self_imposed_restriction: bool — whether person prohibited something lawful.
            divine_correction       : bool — whether revelation corrected this restriction.
            expiation_required      : bool — whether expiation was independently required.

        Returns
        -------
        dict with keys:
            vow_validity       : str  — 'valid', 'invalid_if_haram', or 'lifted'.
            kaffarah_required  : bool — whether expiation (kaffarah) is obligatory.
            restriction_lifted : bool — whether restriction no longer applies.
            divine_override    : bool — whether divine decree overrides human vow.
        """
        self_imposed_restriction: bool = bool(inputs.get("self_imposed_restriction", True))
        divine_correction: bool = bool(inputs.get("divine_correction", True))
        _expiation_required: bool = bool(inputs.get("expiation_required", True))

        if not self_imposed_restriction:
            vow_validity = "valid"
            kaffarah_required = False
            restriction_lifted = False
            divine_override_result = False
        elif divine_correction:
            vow_validity = "lifted"
            kaffarah_required = True  # expiation for the vow
            restriction_lifted = True
            divine_override_result = True
        else:
            vow_validity = "invalid_if_haram"
            kaffarah_required = True
            restriction_lifted = False
            divine_override_result = False

        return {
            "vow_validity": vow_validity,
            "kaffarah_required": kaffarah_required,
            "restriction_lifted": restriction_lifted,
            "divine_override": divine_override_result,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_divine = self.compute({"self_imposed_restriction": True, "divine_correction": True})
        r_no_divine = self.compute({"self_imposed_restriction": True, "divine_correction": False})
        r_no_restriction = self.compute({"self_imposed_restriction": False, "divine_correction": False})

        # Check 1: divine correction lifts restriction
        checks.append({
            "name": "divine_lifts_restriction",
            "passed": r_divine["restriction_lifted"] is True,
            "detail": "Divine correction removes the self-imposed restriction",
        })

        # Check 2: kaffarah required when divine correction given
        checks.append({
            "name": "kaffarah_with_divine",
            "passed": r_divine["kaffarah_required"] is True,
            "detail": "Expiation is required even when restriction is lifted by revelation",
        })

        # Check 3: no restriction → vow is valid
        checks.append({
            "name": "no_restriction_valid",
            "passed": r_no_restriction["vow_validity"] == "valid",
            "detail": "No self-imposed restriction means vow is valid",
        })

        # Check 4: self-imposed without divine → invalid_if_haram
        checks.append({
            "name": "self_imposed_invalid",
            "passed": r_no_divine["vow_validity"] == "invalid_if_haram",
            "detail": "Self-imposed restriction without divine correction is invalid",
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
