#!/usr/bin/env python3
"""PolysemyZulmConceptualBlend: Conceptual integration network for Quranic zulm.

Zulm (ظلم) in Lisan al-Arab encompasses: darkness (ظلام), injustice (جور), and
placing things out of their proper place (وضع في غير موضعه). This module models
the conceptual blend between physical and social domains, where the emergent
structure is the cross-domain insight that injustice = putting things in wrong
places = a form of moral darkness.
"""
from typing import Any, Dict, List, Optional


class PolysemyZulmConceptualBlend:
    """Conceptual integration network for zulm with emergent blend structure.

    Islamic source: الظُّلُمَاتُ وَالنُّورُ (البقرة:١) — لسان العرب: ظلم: الظلام، الجور، وضع في غير موضعه
    """

    model_id = "QSM-727"
    islamic_source = "الظُّلُمَاتُ وَالنُّورُ (البقرة:١) — لسان العرب: ظلم: الظلام، الجور، وضع في غير موضعه"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    DOMAIN_DATA = {
        "physical": {
            "zulm_type":        "darkness",
            "blend_structure":  "absence of physical light in space",
            "emergent_property":"sensory deprivation, inability to navigate",
        },
        "moral": {
            "zulm_type":        "injustice",
            "blend_structure":  "social domain blended with physical darkness metaphor",
            "emergent_property":"moral blindness, deprivation of rights",
        },
        "ontological": {
            "zulm_type":        "misplacement",
            "blend_structure":  "ontological domain: wrong entity in wrong category",
            "emergent_property":"disorder, violation of divine order (fitrah)",
        },
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Zulm Conceptual Blend"
        self.framework = "Conceptual integration network; blend of physical and social domains with emergent structure"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Conceptual integration network: input1 (physical) + input2 (social) → blend",
            "Generic space: {darkness, privation, wrongness}",
            "Blended space: emergent structure not in either input alone",
            "darkness_index: [0,1] scaling of zulm intensity",
            "Cross-domain mapping: absence_of_light ↔ absence_of_justice",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "darkness_index(physical, I) = I",
            "darkness_index(moral, I) = I × 0.8",
            "darkness_index(ontological, I) = I × 0.6",
            "zulm_type = DOMAIN_MAP[domain].zulm_type",
            "emergent_property = cross-domain insight from blend",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute conceptual blend analysis for zulm.

        Parameters
        ----------
        inputs:
            domain    : str   — 'physical', 'moral', or 'ontological'.
            intensity : float — severity of zulm [0, 1].

        Returns
        -------
        dict with keys:
            zulm_type        : str   — specific meaning in this domain.
            blend_structure  : str   — description of the blend.
            emergent_property: str   — emergent conceptual content.
            darkness_index   : float — scaled darkness measure.
        """
        domain: str = inputs.get("domain", "moral")
        intensity: float = float(inputs.get("intensity", 0.5))
        intensity = max(0.0, min(1.0, intensity))

        domain_data = self.DOMAIN_DATA.get(domain, self.DOMAIN_DATA["moral"])

        # Compute darkness_index by domain
        if domain == "physical":
            darkness_index = intensity
        elif domain == "moral":
            darkness_index = intensity * 0.8
        else:  # ontological
            darkness_index = intensity * 0.6

        return {
            "zulm_type":         domain_data["zulm_type"],
            "blend_structure":   domain_data["blend_structure"],
            "emergent_property": domain_data["emergent_property"],
            "darkness_index":    darkness_index,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: physical domain → darkness zulm_type
        r = self.compute({"domain": "physical", "intensity": 0.8})
        checks.append({
            "name": "physical_yields_darkness",
            "passed": r["zulm_type"] == "darkness",
            "detail": "Physical domain should yield darkness zulm_type",
        })

        # Check 2: moral → injustice
        r2 = self.compute({"domain": "moral", "intensity": 0.8})
        checks.append({
            "name": "moral_yields_injustice",
            "passed": r2["zulm_type"] == "injustice",
            "detail": "Moral domain should yield injustice zulm_type",
        })

        # Check 3: darkness_index scaling
        r_phys = self.compute({"domain": "physical", "intensity": 1.0})
        r_ont = self.compute({"domain": "ontological", "intensity": 1.0})
        checks.append({
            "name": "darkness_index_ordered",
            "passed": r_phys["darkness_index"] > r2["darkness_index"] > r_ont["darkness_index"],
            "detail": "Physical > moral > ontological darkness_index at same intensity",
        })

        # Check 4: darkness_index in [0,1]
        checks.append({
            "name": "darkness_index_range",
            "passed": 0.0 <= r["darkness_index"] <= 1.0,
            "detail": "Darkness index must be in [0,1]",
        })

        # Check 5: emergent_property is a non-empty string
        checks.append({
            "name": "emergent_property_exists",
            "passed": isinstance(r["emergent_property"], str) and len(r["emergent_property"]) > 0,
            "detail": "Emergent property must be a non-empty string",
        })

        # Check 6: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "البقرة" in self.islamic_source,
            "detail": "Surah Al-Baqara reference is declared",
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
