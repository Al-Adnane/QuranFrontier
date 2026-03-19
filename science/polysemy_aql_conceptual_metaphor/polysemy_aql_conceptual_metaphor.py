#!/usr/bin/env python3
"""PolysemyAqlConceptualMetaphor: Conceptual metaphor mapping for Quranic root aql.

The root aql (عقل) in Lisan al-Arab carries: bind-a-camel (concrete), understand
(cognitive), blood-money/diya (legal), self-restraint (moral). This module models
the conceptual metaphor where the concrete physical act (binding a camel with a
rope) maps onto the abstract cognitive and moral domains, preserving image-schema
structure.
"""
from typing import Any, Dict, List, Optional


class PolysemyAqlConceptualMetaphor:
    """Conceptual metaphor model: BIND (physical) → UNDERSTAND (cognitive).

    Islamic source: أَفَلَا تَعْقِلُونَ (البقرة:٤٤) — لسان العرب: عقل: شد ناقة، فهم، منع النفس، الدية
    """

    model_id = "QSM-723"
    islamic_source = "أَفَلَا تَعْقِلُونَ (البقرة:٤٤) — لسان العرب: عقل: شد ناقة، فهم، منع النفس، الدية"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    DOMAIN_MAP = {
        "physical":  {
            "primary_meaning":  "bind",
            "metaphor_source":  "tying camel's leg with rope",
            "metaphor_target":  "physical constraint of movement",
            "image_schema":     "CONTAINER",
            "abstraction_level": 0,
        },
        "cognitive": {
            "primary_meaning":  "understand",
            "metaphor_source":  "binding camel",
            "metaphor_target":  "grasping and holding a concept in mind",
            "image_schema":     "CONTAINER",
            "abstraction_level": 2,
        },
        "legal":     {
            "primary_meaning":  "blood_money",
            "metaphor_source":  "binding debt/obligation",
            "metaphor_target":  "legal obligation to pay diya",
            "image_schema":     "CONTAINER",
            "abstraction_level": 1,
        },
        "moral":     {
            "primary_meaning":  "self_restraint",
            "metaphor_source":  "binding oneself",
            "metaphor_target":  "restraining the nafs from wrong action",
            "image_schema":     "CONTAINER",
            "abstraction_level": 3,
        },
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Aql Conceptual Metaphor"
        self.framework = "Conceptual metaphor mapping: concrete (bind camel) → abstract (understand); image-schema preservation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Conceptual metaphor: SOURCE_DOMAIN → TARGET_DOMAIN via mapping M",
            "Image schema preservation: CONTAINER schema maps across domains",
            "Abstraction gradient: level ∈ {0=physical, 1=legal, 2=cognitive, 3=moral}",
            "Cross-domain mapping: φ: SOURCE → TARGET, structure-preserving",
            "Object role: camel (physical) → concept (cognitive) → person (moral)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "meaning(domain) = DOMAIN_MAP[domain].primary_meaning",
            "abstraction_level: physical=0, legal=1, cognitive=2, moral=3",
            "image_schema = CONTAINER (restraint keeps entity inside boundary)",
            "metaphor: UNDERSTANDING IS BINDING/GRASPING",
            "self_restraint = reflexive application: aql applied to nafs",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute conceptual metaphor analysis for aql.

        Parameters
        ----------
        inputs:
            usage_domain : str — one of 'physical', 'cognitive', 'legal', 'moral'.
            object       : str — the object being bound/understood (informational).

        Returns
        -------
        dict with keys:
            primary_meaning  : str — dominant meaning in this domain.
            metaphor_source  : str — concrete source domain description.
            metaphor_target  : str — abstract target domain description.
            image_schema     : str — underlying image schema (CONTAINER).
            abstraction_level: int — 0 (most concrete) to 3 (most abstract).
        """
        usage_domain: str = inputs.get("usage_domain", "cognitive")
        _object: str = inputs.get("object", "")

        domain_data = self.DOMAIN_MAP.get(usage_domain, self.DOMAIN_MAP["cognitive"])

        return {
            "primary_meaning":   domain_data["primary_meaning"],
            "metaphor_source":   domain_data["metaphor_source"],
            "metaphor_target":   domain_data["metaphor_target"],
            "image_schema":      domain_data["image_schema"],
            "abstraction_level": domain_data["abstraction_level"],
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: physical domain → bind
        r_phys = self.compute({"usage_domain": "physical", "object": "camel"})
        checks.append({
            "name": "physical_yields_bind",
            "passed": r_phys["primary_meaning"] == "bind",
            "detail": "Physical domain should yield 'bind' meaning",
        })

        # Check 2: cognitive domain → understand
        r_cog = self.compute({"usage_domain": "cognitive", "object": "verse"})
        checks.append({
            "name": "cognitive_yields_understand",
            "passed": r_cog["primary_meaning"] == "understand",
            "detail": "Cognitive domain should yield 'understand' meaning",
        })

        # Check 3: moral domain → self_restraint (highest abstraction)
        r_moral = self.compute({"usage_domain": "moral"})
        checks.append({
            "name": "moral_highest_abstraction",
            "passed": r_moral["abstraction_level"] == 3,
            "detail": "Moral domain has highest abstraction level (3)",
        })

        # Check 4: image_schema = CONTAINER across all domains
        checks.append({
            "name": "container_schema_preserved",
            "passed": all(
                self.compute({"usage_domain": d})["image_schema"] == "CONTAINER"
                for d in ["physical", "cognitive", "legal", "moral"]
            ),
            "detail": "CONTAINER image schema should be preserved across all domains",
        })

        # Check 5: abstraction ordering physical < legal < cognitive < moral
        r_legal = self.compute({"usage_domain": "legal"})
        checks.append({
            "name": "abstraction_ordering",
            "passed": (r_phys["abstraction_level"] < r_legal["abstraction_level"] <
                       r_cog["abstraction_level"] < r_moral["abstraction_level"]),
            "detail": "Abstraction levels must be ordered 0 < 1 < 2 < 3",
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
