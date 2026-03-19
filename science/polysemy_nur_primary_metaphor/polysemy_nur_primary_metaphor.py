#!/usr/bin/env python3
"""PolysemyNurPrimaryMetaphor: Primary metaphor LIGHT→KNOWLEDGE for Quranic nur.

Nur (نور) in Lisan al-Arab: physical light (الضوء), guidance (الهداية), Quran (القرآن),
the Prophet ﷺ (النبي), knowledge/understanding (العلم). The primary metaphor
KNOWING IS SEEING / UNDERSTANDING IS LIGHT structures the semantic extensions
from the physical to the spiritual domain.
"""
from typing import Any, Dict, List, Optional


class PolysemyNurPrimaryMetaphor:
    """Primary metaphor LIGHT→KNOWLEDGE for nur with illumination scoring.

    Islamic source: اللَّهُ نُورُ السَّمَاوَاتِ وَالْأَرْضِ (النور:٣٥) — لسان العرب: نور: الضوء، الهداية، القرآن، النبي ﷺ، العلم
    """

    model_id = "QSM-735"
    islamic_source = "اللَّهُ نُورُ السَّمَاوَاتِ وَالْأَرْضِ (النور:٣٥) — لسان العرب: نور: الضوء، الهداية، القرآن، النبي ﷺ، العلم"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    DOMAIN_MAP = {
        "physical": {
            "nur_type":          "physical_light",
            "brightness_metaphor": "electromagnetic radiation in visible spectrum",
            "illumination_score":  0.5,
            "darkness_contrast":   "zalaam/darkness",
        },
        "guidance": {
            "nur_type":          "hidayah_light",
            "brightness_metaphor": "GUIDANCE IS LIGHT: seeing the right path",
            "illumination_score":  0.9,
            "darkness_contrast":   "dalal/misguidance",
        },
        "revelation": {
            "nur_type":          "quranic_light",
            "brightness_metaphor": "QURAN IS LIGHT: illuminating truth",
            "illumination_score":  1.0,
            "darkness_contrast":   "kufr/disbelief",
        },
        "prophetic": {
            "nur_type":          "prophetic_light",
            "brightness_metaphor": "PROPHET IS LIGHT: سراجاً منيرًا",
            "illumination_score":  0.95,
            "darkness_contrast":   "jahl/ignorance",
        },
        "knowledge": {
            "nur_type":          "ilm_light",
            "brightness_metaphor": "KNOWLEDGE IS LIGHT: understanding as illumination",
            "illumination_score":  0.85,
            "darkness_contrast":   "jahl/ignorance",
        },
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Nur Primary Metaphor"
        self.framework = "Primary metaphor LIGHT→KNOWLEDGE; cognitive linguistics source→target mapping"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Primary metaphor: SOURCE (light) → TARGET (knowledge/guidance)",
            "Cognitive mapping: φ: LIGHT → KNOWLEDGE preserving structure",
            "Illumination score ∈ [0,1]: degree of metaphorical extension",
            "Darkness contrast: antonym pairing in each domain",
            "Entailments: source entailments map to target domain",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "illumination_score: physical=0.5, guidance=0.9, prophetic=0.95, revelation=1.0",
            "nur_type = DOMAIN_MAP[domain].nur_type",
            "brightness_metaphor = description of SOURCE→TARGET mapping",
            "darkness_contrast: zalaam/dalal/kufr/jahl depending on domain",
            "ordering: revelation > prophetic > guidance > knowledge > physical",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute primary metaphor analysis for nur.

        Parameters
        ----------
        inputs:
            referent : str — the thing being described as nur (for logging).
            domain   : str — 'physical', 'guidance', 'revelation', 'prophetic', 'knowledge'.

        Returns
        -------
        dict with keys:
            nur_type           : str   — specific type of nur.
            brightness_metaphor: str   — metaphor description.
            illumination_score : float — degree of illumination [0,1].
            darkness_contrast  : str   — contrasting term.
        """
        _referent: str = inputs.get("referent", "")
        domain: str = inputs.get("domain", "guidance")

        domain_data = self.DOMAIN_MAP.get(domain, self.DOMAIN_MAP["guidance"])

        return {
            "nur_type": domain_data["nur_type"],
            "brightness_metaphor": domain_data["brightness_metaphor"],
            "illumination_score": domain_data["illumination_score"],
            "darkness_contrast": domain_data["darkness_contrast"],
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: revelation → illumination_score=1.0
        r = self.compute({"domain": "revelation"})
        checks.append({
            "name": "revelation_max_illumination",
            "passed": r["illumination_score"] == 1.0,
            "detail": "Revelation domain should have maximum illumination score of 1.0",
        })

        # Check 2: prophetic > guidance in illumination
        r2 = self.compute({"domain": "prophetic"})
        r3 = self.compute({"domain": "guidance"})
        checks.append({
            "name": "illumination_ordering",
            "passed": r["illumination_score"] > r2["illumination_score"] > r3["illumination_score"],
            "detail": "Illumination ordering: revelation > prophetic > guidance",
        })

        # Check 3: physical domain → lowest illumination score
        r4 = self.compute({"domain": "physical"})
        checks.append({
            "name": "physical_lowest",
            "passed": r4["illumination_score"] < r3["illumination_score"],
            "detail": "Physical domain should have lowest illumination score",
        })

        # Check 4: illumination_score in [0,1]
        checks.append({
            "name": "illumination_range",
            "passed": all(
                0.0 <= self.compute({"domain": d})["illumination_score"] <= 1.0
                for d in self.DOMAIN_MAP
            ),
            "detail": "All illumination scores must be in [0,1]",
        })

        # Check 5: darkness_contrast is non-empty
        checks.append({
            "name": "darkness_contrast_exists",
            "passed": all(
                len(self.compute({"domain": d})["darkness_contrast"]) > 0
                for d in self.DOMAIN_MAP
            ),
            "detail": "All domains must have a darkness contrast term",
        })

        # Check 6: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "النور" in self.islamic_source,
            "detail": "Surah Al-Nur reference is declared",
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
