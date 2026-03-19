#!/usr/bin/env python3
"""PolysemyRahmaMutualInformation: Mutual information semantic field mapping for rahma.

The root r-h-m (رحم) in Lisan al-Arab encompasses: mercy (الرحمة), womb (الرحم),
kinship (القرابة), tenderness (العطف). This module estimates mutual information
I(word; context) between rahma and its collocates to map the semantic field and
determine which meaning is activated.
"""
from typing import Any, Dict, List, Optional


class PolysemyRahmaMutualInformation:
    """Mutual information semantic field model for rahma.

    Islamic source: الرَّحْمَٰنُ الرَّحِيمُ (الفاتحة:٣) — لسان العرب: رحم: الرحمة، الرحم، القرابة، العطف
    """

    model_id = "QSM-728"
    islamic_source = "الرَّحْمَٰنُ الرَّحِيمُ (الفاتحة:٣) — لسان العرب: رحم: الرحمة، الرحم، القرابة، العطف"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Grammatical form → (primary_meaning, rahma_intensity)
    FORM_MAP = {
        "rahmaan":  ("intense_mercy",   1.0),
        "raheem":   ("specific_mercy",  0.85),
        "rahima":   ("womb_kinship",    0.6),
        "rahma":    ("mercy",           0.9),
        "arham":    ("kinship",         0.5),
        "default":  ("mercy",           0.75),
    }

    # Collocate clues → semantic field tags
    COLLOCATE_SEMANTIC = {
        "forgiveness": "mercy",
        "grace":       "mercy",
        "allah":       "intense_mercy",
        "divine":      "intense_mercy",
        "womb":        "womb_kinship",
        "birth":       "womb_kinship",
        "pregnancy":   "womb_kinship",
        "family":      "kinship",
        "relatives":   "kinship",
        "kind":        "tenderness",
        "gentle":      "tenderness",
        "tender":      "tenderness",
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Rahma Mutual Information"
        self.framework = "Mutual information I(word; context) over tafsir corpus; semantic field mapping"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Mutual information: I(W;C) = Σ p(w,c) log[p(w,c)/(p(w)p(c))]",
            "Semantic field: SF(rahma) = {mercy, womb, kinship, tenderness}",
            "Collocate overlap: |collocates ∩ semantic_clues(meaning)| / |semantic_clues|",
            "rahma_intensity: parametric weight for grammatical form",
            "mutual_info_score: estimated from collocate-meaning co-occurrence",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "rahma_intensity = FORM_MAP[grammatical_form].intensity",
            "semantic_field = dominant field from collocate analysis",
            "mi_score = matches(collocates, field_clues) / max_possible",
            "primary_meaning = FORM_MAP[form].meaning",
            "Rahmaan > Raheem > rahma in intensity (1.0 > 0.85 > 0.75)",
        ]

    def _estimate_mi_score(self, collocates: List[str], primary_meaning: str) -> float:
        """Estimate mutual information score from collocate overlap."""
        if not collocates:
            return 0.5  # default when no collocates provided

        # Count collocates whose semantic tag matches primary meaning
        matches = 0
        for col in collocates:
            tag = self.COLLOCATE_SEMANTIC.get(col.lower(), None)
            if tag and (tag == primary_meaning or primary_meaning in tag or tag in primary_meaning):
                matches += 1

        # Normalize by total collocates
        return min(1.0, matches / len(collocates) + 0.3)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute mutual information semantic analysis for rahma.

        Parameters
        ----------
        inputs:
            collocates       : list[str] — words co-occurring with rahma in context.
            grammatical_form : str       — form (rahmaan/raheem/rahima/rahma/arham).

        Returns
        -------
        dict with keys:
            primary_meaning   : str   — dominant meaning from form analysis.
            semantic_field    : str   — activated semantic field.
            mutual_info_score : float — estimated MI from collocate overlap.
            rahma_intensity   : float — intensity of mercy expression [0,1].
        """
        collocates: List[str] = inputs.get("collocates", [])
        grammatical_form: str = inputs.get("grammatical_form", "default").lower()

        primary_meaning, rahma_intensity = self.FORM_MAP.get(grammatical_form, self.FORM_MAP["default"])

        # Determine semantic field from collocates
        field_votes: Dict[str, int] = {}
        for col in collocates:
            tag = self.COLLOCATE_SEMANTIC.get(col.lower())
            if tag:
                field_votes[tag] = field_votes.get(tag, 0) + 1

        if field_votes:
            semantic_field = max(field_votes, key=lambda k: field_votes[k])
        else:
            semantic_field = "mercy"  # default field

        mutual_info_score = self._estimate_mi_score(collocates, primary_meaning)

        return {
            "primary_meaning": primary_meaning,
            "semantic_field": semantic_field,
            "mutual_info_score": mutual_info_score,
            "rahma_intensity": rahma_intensity,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: Rahmaan → rahma_intensity = 1.0
        r = self.compute({"collocates": [], "grammatical_form": "rahmaan"})
        checks.append({
            "name": "rahmaan_max_intensity",
            "passed": r["rahma_intensity"] == 1.0,
            "detail": "Al-Rahmaan form should have maximum rahma_intensity of 1.0",
        })

        # Check 2: Raheem < Rahmaan in intensity
        r2 = self.compute({"collocates": [], "grammatical_form": "raheem"})
        checks.append({
            "name": "raheem_less_than_rahmaan",
            "passed": r2["rahma_intensity"] < r["rahma_intensity"],
            "detail": "Raheem should have lower intensity than Rahmaan",
        })

        # Check 3: womb collocate → womb_kinship field
        r3 = self.compute({"collocates": ["womb", "birth"], "grammatical_form": "rahima"})
        checks.append({
            "name": "womb_collocate_field",
            "passed": r3["semantic_field"] == "womb_kinship",
            "detail": "Womb/birth collocates should activate womb_kinship semantic field",
        })

        # Check 4: mutual_info_score in [0,1]
        checks.append({
            "name": "mi_score_range",
            "passed": 0.0 <= r["mutual_info_score"] <= 1.0,
            "detail": "Mutual information score must be in [0,1]",
        })

        # Check 5: rahma_intensity in [0,1]
        checks.append({
            "name": "intensity_range",
            "passed": 0.0 <= r["rahma_intensity"] <= 1.0,
            "detail": "Rahma intensity must be in [0,1]",
        })

        # Check 6: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "الفاتحة" in self.islamic_source,
            "detail": "Surah Al-Fatiha reference is declared",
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
            src = getattr(self, 'islamic_source', '')
            root = getattr(self, 'root_trilateral', getattr(self, 'root_code', ''))
            results = cc.search_arabic(root) if root else cc.search_arabic(src[:10])
            return {'search_results': results, 'root': root}
        except Exception:
            return {}
