#!/usr/bin/env python3
"""PolysemyIlmKnowledgeTypes: Knowledge representation types for Quranic ilm.

Ilm (علم) in Lisan al-Arab carries: perception/comprehension (الإدراك), witnessing
(الشهود), information/report (الخبر), sign/mark (العلامة), teaching (التعليم).
This module models the epistemological distinctions: acquaintance knowledge,
propositional knowledge, procedural knowledge, and witnessing (shahada).
"""
from typing import Any, Dict, List, Optional


class PolysemyIlmKnowledgeTypes:
    """Knowledge type classifier for ilm.

    Islamic source: وَعَلَّمَ آدَمَ الْأَسْمَاءَ كُلَّهَا (البقرة:٣١) — لسان العرب: علم: الإدراك، الشهود، الخبر، العلامة، التعليم
    """

    model_id = "QSM-731"
    islamic_source = "وَعَلَّمَ آدَمَ الْأَسْمَاءَ كُلَّهَا (البقرة:٣١) — لسان العرب: علم: الإدراك، الشهود، الخبر، العلامة، التعليم"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    KNOWLEDGE_MAP = {
        "acquaintance": {
            "ilm_type": "direct_acquaintance",
            "certainty_level": 0.9,
            "source_type": "experiential",
            "transmission_mode": "direct",
        },
        "propositional": {
            "ilm_type": "propositional_knowledge",
            "certainty_level": 0.7,
            "source_type": "inferential",
            "transmission_mode": "mediated",
        },
        "procedural": {
            "ilm_type": "procedural_skill",
            "certainty_level": 0.8,
            "source_type": "practical",
            "transmission_mode": "direct",
        },
        "witnessing": {
            "ilm_type": "shahada_witnessing",
            "certainty_level": 1.0,
            "source_type": "divine_revelation",
            "transmission_mode": "revealed",
        },
    }

    DEFAULT_MODE = "propositional"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Ilm Knowledge Types"
        self.framework = "Knowledge representation: acquaintance vs propositional vs procedural knowledge types"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Knowledge tripartition: acquaintance(K_a), propositional(K_p), procedural(K_pr)",
            "Witnessing mode: K_w ⊂ K_a — direct divine witnessing",
            "Certainty ordering: K_w > K_a > K_pr > K_p",
            "Transmission mode: direct | mediated | revealed",
            "Source type: experiential | inferential | practical | divine_revelation",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "ilm_type = KNOWLEDGE_MAP[mode].ilm_type",
            "certainty_level: witnessing=1.0, acquaintance=0.9, procedural=0.8, propositional=0.7",
            "transmission_mode: direct/mediated/revealed",
            "source_type: experiential/inferential/practical/divine_revelation",
            "certainty ordering: shahada > acquaintance > procedural > propositional",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Classify ilm by knowledge type.

        Parameters
        ----------
        inputs:
            knowledge_mode : str — acquaintance/propositional/procedural/witnessing.
            subject        : str — knower (for logging).
            object         : str — thing known (for logging).

        Returns
        -------
        dict with keys:
            ilm_type         : str   — specific knowledge type.
            certainty_level  : float — epistemic certainty [0,1].
            source_type      : str   — epistemological source.
            transmission_mode: str   — how knowledge is transmitted.
        """
        knowledge_mode: str = inputs.get("knowledge_mode", self.DEFAULT_MODE)
        _subject: str = inputs.get("subject", "")
        _object: str = inputs.get("object", "")

        data = self.KNOWLEDGE_MAP.get(knowledge_mode, self.KNOWLEDGE_MAP[self.DEFAULT_MODE])

        return {
            "ilm_type": data["ilm_type"],
            "certainty_level": data["certainty_level"],
            "source_type": data["source_type"],
            "transmission_mode": data["transmission_mode"],
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: witnessing → certainty=1.0
        r = self.compute({"knowledge_mode": "witnessing"})
        checks.append({
            "name": "witnessing_max_certainty",
            "passed": r["certainty_level"] == 1.0,
            "detail": "Witnessing (shahada) mode should have certainty=1.0",
        })

        # Check 2: witnessing → revealed transmission
        checks.append({
            "name": "witnessing_revealed",
            "passed": r["transmission_mode"] == "revealed",
            "detail": "Witnessing transmission mode must be 'revealed'",
        })

        # Check 3: acquaintance > propositional in certainty
        r2 = self.compute({"knowledge_mode": "acquaintance"})
        r3 = self.compute({"knowledge_mode": "propositional"})
        checks.append({
            "name": "certainty_ordering",
            "passed": r["certainty_level"] > r2["certainty_level"] > r3["certainty_level"],
            "detail": "Certainty ordering: witnessing > acquaintance > propositional",
        })

        # Check 4: certainty in [0,1]
        checks.append({
            "name": "certainty_range",
            "passed": all(
                0.0 <= self.compute({"knowledge_mode": m})["certainty_level"] <= 1.0
                for m in self.KNOWLEDGE_MAP
            ),
            "detail": "All certainty levels must be in [0,1]",
        })

        # Check 5: Islamic source present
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
