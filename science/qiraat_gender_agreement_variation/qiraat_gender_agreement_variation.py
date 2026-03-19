#!/usr/bin/env python3
"""QiraatGenderAgreementVariation: Gender feature geometry in Quranic reading variants.

Gender agreement variation across Quranic readings (qira'at) reflects the rich
morphosyntactic flexibility of Classical Arabic. Variant readings by transmitters
such as al-Duri and al-Susi exhibit systematic [±FEM] feature marking differences
between verbs and their nominal arguments. Full agreement signals canonical syntax;
partial or mismatched agreement may signal semantic generalization or emphasis.
"""
from typing import Any, Dict, List, Optional


class QiraatGenderAgreementVariation:
    """Gender feature geometry model for Quranic reading variants.

    Islamic source: اختلاف التذكير والتأنيث في القراءات — الدوري/السوسي —
    النشر في القراءات العشر، ابن الجزري.
    Gender agreement mismatches in qira'at are modelled via feature geometry
    with [±FEM] marking on verb vs noun; agreement mismatch resolution signals
    emphasis or semantic generalization.
    """

    model_id = "QSM-712"
    islamic_source = (
        "اختلاف التذكير والتأنيث في القراءات — الدوري/السوسي — "
        "النشر في القراءات العشر، ابن الجزري"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Gender Agreement Variation"
        self.framework = (
            "Gender feature geometry: [±FEM] marking on verb vs noun; "
            "agreement mismatch resolution"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Feature geometry: F = {[+FEM], [-FEM]} for nouns and verbs",
            "Agreement function: A(v, n) = 1 if F(v) = F(n), else 0",
            "Agreement score: S = 1.0 (full), 0.5 (partial/mismatch)",
            "Markedness: marked_reading = True when agreement deviates from canonical",
            "Semantic effect: mismatch → generalization or emphasis reading",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "agreement_score = 1.0 if agreement_type == 'full'",
            "agreement_score = 0.5 if agreement_type in ('partial', 'mismatch')",
            "marked_reading = agreement_type != 'full'",
            "semantic_effect = 'emphasis/generalization' if mismatch else 'canonical'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute gender agreement analysis for a Quranic reading variant.

        Parameters
        ----------
        inputs:
            noun_gender     : str — "masculine" or "feminine".
            verb_gender     : str — "masculine" or "feminine".
            agreement_type  : str — "full", "partial", or "mismatch".

        Returns
        -------
        dict with keys:
            grammatical_status : str — description of the agreement status.
            semantic_effect    : str — semantic interpretation of the pattern.
            agreement_score    : float — 1.0 (full), 0.5 (partial/mismatch).
            marked_reading     : bool — True for non-canonical agreement.
        """
        noun_gender: str = inputs.get("noun_gender", "masculine")
        verb_gender: str = inputs.get("verb_gender", "masculine")
        agreement_type: str = inputs.get("agreement_type", "full")

        # Normalise
        noun_gender = noun_gender.lower().strip()
        verb_gender = verb_gender.lower().strip()
        agreement_type = agreement_type.lower().strip()

        if agreement_type == "full":
            agreement_score = 1.0
            grammatical_status = (
                f"Full agreement: verb [{verb_gender}] matches noun [{noun_gender}]"
            )
            semantic_effect = "canonical agreement; no additional semantic loading"
            marked_reading = False
        elif agreement_type == "partial":
            agreement_score = 0.5
            grammatical_status = (
                f"Partial agreement: verb [{verb_gender}] partially matches noun [{noun_gender}]"
            )
            semantic_effect = (
                "partial agreement; possible semantic generalization or collective reading"
            )
            marked_reading = True
        else:
            # mismatch
            agreement_score = 0.5
            grammatical_status = (
                f"Mismatch: verb [{verb_gender}] does not agree with noun [{noun_gender}]"
            )
            semantic_effect = (
                "agreement mismatch signals emphasis or semantic generalization; "
                "marked qira'a variant"
            )
            marked_reading = True

        return {
            "grammatical_status": grammatical_status,
            "semantic_effect": semantic_effect,
            "agreement_score": agreement_score,
            "marked_reading": marked_reading,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: full agreement gives score 1.0
        r = self.compute({"noun_gender": "feminine", "verb_gender": "feminine", "agreement_type": "full"})
        checks.append({
            "name": "full_agreement_score",
            "passed": r["agreement_score"] == 1.0 and not r["marked_reading"],
            "detail": "Full agreement yields score 1.0 and not marked",
        })

        # Check 2: mismatch gives score 0.5 and marked_reading True
        r2 = self.compute({"noun_gender": "feminine", "verb_gender": "masculine", "agreement_type": "mismatch"})
        checks.append({
            "name": "mismatch_score",
            "passed": r2["agreement_score"] == 0.5 and r2["marked_reading"],
            "detail": "Mismatch yields score 0.5 and marked_reading True",
        })

        # Check 3: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "النشر" in self.islamic_source,
            "detail": "Al-Nashr reference is declared",
        })

        # Check 4: partial agreement is also marked
        r3 = self.compute({"noun_gender": "masculine", "verb_gender": "feminine", "agreement_type": "partial"})
        checks.append({
            "name": "partial_marked",
            "passed": r3["marked_reading"] is True,
            "detail": "Partial agreement is a marked reading",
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
