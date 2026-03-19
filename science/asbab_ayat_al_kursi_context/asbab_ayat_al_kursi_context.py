#!/usr/bin/env python3
"""AsbabAyatAlKursiContext: Information density model for Ayat al-Kursi (QSM-758).

Occasion of Revelation: Al-Baqarah 2:255. Ayat al-Kursi was revealed at night
and the Prophet (peace be upon him) was informed of its greatness. Modelled
as an information-density analysis where the theological content per word is
measured as the entropy of divine attributes packed into a single verse, yielding
a high theological completeness score.
"""
import math
from typing import Any, Dict, List, Optional


class AsbabAyatAlKursiContext:
    """Information density model for Ayat al-Kursi theological content.

    Islamic source: أسباب نزول آية الكرسي (البقرة:٢٥٥) — نزلت ليلاً والنبي
    ﷺ أُخبر بعظمتها — أسباب النزول والفضائل.
    """

    model_id = "QSM-758"
    islamic_source = (
        "أسباب نزول آية الكرسي (البقرة:٢٥٥) — نزلت ليلاً والنبي ﷺ أُخبر "
        "بعظمتها — أسباب النزول والفضائل"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Ayat al-Kursi contains approximately 50 words and 10 key divine attributes
    STANDARD_ATTRIBUTES = 10
    STANDARD_WORDS = 50

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Ayat Al-Kursi Context"
        self.framework = (
            "Information density: theological content per word; entropy of divine attributes"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Information density: ID = attributes_count / words",
            "Attribute entropy: H = log2(attributes_count)",
            "Theological completeness: TC = min(1.0, attributes_count / 10)",
            "Ajr multiplier: AM = TC × repetition_factor",
            "Shannon information: I = -log2(P(attribute)) per attribute",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "info_density = attributes_count / words",
            "attribute_entropy = log2(attributes_count)",
            "theological_completeness = min(1.0, attributes_count / 10)",
            "ajr_multiplier = theological_completeness * repetition_factor",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute information density metrics for Ayat al-Kursi.

        Parameters
        ----------
        inputs:
            attributes_count  : int   — number of divine attributes mentioned.
            words             : int   — number of words in the verse.
            repetition_factor : float — multiplier for repeated recitation reward.

        Returns
        -------
        dict with keys:
            info_density            : float — attributes per word.
            attribute_entropy       : float — Shannon entropy of attributes in bits.
            theological_completeness: float — completeness relative to 10 standard attributes.
            ajr_multiplier          : float — reward multiplier for recitation.
        """
        attributes_count: int = max(1, int(inputs.get("attributes_count", self.STANDARD_ATTRIBUTES)))
        words: int = max(1, int(inputs.get("words", self.STANDARD_WORDS)))
        repetition_factor: float = max(0.0, float(inputs.get("repetition_factor", 1.0)))

        info_density = attributes_count / words
        attribute_entropy = math.log2(attributes_count)
        theological_completeness = min(1.0, attributes_count / 10.0)
        ajr_multiplier = theological_completeness * repetition_factor

        return {
            "info_density": info_density,
            "attribute_entropy": attribute_entropy,
            "theological_completeness": theological_completeness,
            "ajr_multiplier": ajr_multiplier,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_standard = self.compute({
            "attributes_count": 10, "words": 50, "repetition_factor": 1.0
        })
        r_high = self.compute({
            "attributes_count": 15, "words": 50, "repetition_factor": 2.0
        })

        # Check 1: info_density > 0
        checks.append({
            "name": "info_density_positive",
            "passed": r_standard["info_density"] > 0.0,
            "detail": "Information density is positive",
        })

        # Check 2: more attributes → higher entropy
        checks.append({
            "name": "more_attributes_higher_entropy",
            "passed": r_high["attribute_entropy"] > r_standard["attribute_entropy"],
            "detail": "More divine attributes yield higher information entropy",
        })

        # Check 3: theological_completeness at 10 attributes = 1.0
        checks.append({
            "name": "completeness_at_10",
            "passed": r_standard["theological_completeness"] == 1.0,
            "detail": "10 attributes yields maximum theological completeness",
        })

        # Check 4: ajr_multiplier scales with repetition
        checks.append({
            "name": "ajr_scales_with_repetition",
            "passed": r_high["ajr_multiplier"] > r_standard["ajr_multiplier"],
            "detail": "Repeated recitation multiplies the reward",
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
