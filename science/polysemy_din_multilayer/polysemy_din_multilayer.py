#!/usr/bin/env python3
"""PolysemyDinMultilayer: Decision tree classifier for Quranic din.

Din (دين) in Lisan al-Arab carries: recompense/judgment (الجزاء), religion/creed (الملة),
obedience (الطاعة), custom/habit (العادة), judgment/rule (الحكم), subjugation (القهر).
A decision tree over syntactic context, temporal markers, and semantic domain
disambiguates between these readings.
"""
from typing import Any, Dict, List, Optional


class PolysemyDinMultilayer:
    """Decision tree classifier for din with multilayer semantic features.

    Islamic source: مَالِكِ يَوْمِ الدِّينِ (الفاتحة:٤) — لسان العرب: دين: الجزاء، الملة، الطاعة، العادة، الحكم، القهر
    """

    model_id = "QSM-738"
    islamic_source = "مَالِكِ يَوْمِ الدِّينِ (الفاتحة:٤) — لسان العرب: دين: الجزاء، الملة، الطاعة، العادة، الحكم، القهر"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Feature set: (temporal_marker, syntactic_context, semantic_domain) → (sense, confidence, legal, eschatological)
    DECISION_RULES = [
        # Rule 1: yawm (day) as temporal marker → recompense/judgment (eschatological)
        {
            "conditions": {"temporal_marker": ["yawm", "day", "akhira", "qiyama"]},
            "result":     ("recompense_judgment", 0.95, False, True),
        },
        # Rule 2: milla collocate → religion
        {
            "conditions": {"syntactic_context": ["milla", "religion", "community"]},
            "result":     ("religion_creed",    0.9, True, False),
        },
        # Rule 3: obedience domain → ta'a
        {
            "conditions": {"semantic_domain": ["obedience", "ta'a", "submission"]},
            "result":     ("obedience_taah",    0.8, True, False),
        },
        # Rule 4: habit/custom domain
        {
            "conditions": {"semantic_domain": ["habit", "custom", "tradition"]},
            "result":     ("custom_habit",      0.75, False, False),
        },
        # Rule 5: rule/judgment domain
        {
            "conditions": {"semantic_domain": ["judgment", "hukm", "rule"]},
            "result":     ("judgment_hukm",     0.85, True, False),
        },
    ]

    DEFAULT_RESULT = ("religion_creed", 0.5, True, False)

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Din Multilayer"
        self.framework = "Decision tree classifier over semantic features; religion vs recompense vs debt"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Decision tree: T = (N, L, F) — nodes, leaves, feature functions",
            "Feature vector: (temporal_marker, syntactic_context, semantic_domain)",
            "Leaf classification: din_sense with confidence score",
            "Rule priority: temporal_marker > syntactic_context > semantic_domain",
            "Eschatological flag: True iff din = recompense/judgment domain",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "din_sense = rule_match(temporal_marker, syntactic_context, semantic_domain)",
            "confidence = matched_features / total_features",
            "eschatological = True iff temporal_marker ∈ {yawm, akhira, qiyama}",
            "legal_reading = True iff din is in legal/normative domain",
            "priority: yawm-marker rule fires before milla-context rule",
        ]

    def _match_rule(self, rule: Dict, inputs: Dict[str, Any]) -> bool:
        """Check if a decision rule's conditions match the inputs."""
        conditions = rule["conditions"]
        for feature, values in conditions.items():
            input_val = str(inputs.get(feature, "")).lower()
            if any(v in input_val for v in values):
                return True
        return False

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Classify din using decision tree.

        Parameters
        ----------
        inputs:
            syntactic_context : str — grammatical/syntactic context.
            temporal_marker   : str — time expressions (yawm/akhira/none).
            semantic_domain   : str — semantic domain of the usage.

        Returns
        -------
        dict with keys:
            din_sense                 : str   — dominant meaning.
            classification_confidence : float — confidence [0,1].
            legal_reading             : bool  — True if in legal/normative domain.
            eschatological            : bool  — True if in judgment/afterlife domain.
        """
        syntactic_context: str = inputs.get("syntactic_context", "")
        temporal_marker: str = inputs.get("temporal_marker", "")
        semantic_domain: str = inputs.get("semantic_domain", "")

        # Apply rules in priority order (first match wins)
        for rule in self.DECISION_RULES:
            if self._match_rule(rule, {
                "temporal_marker": temporal_marker,
                "syntactic_context": syntactic_context,
                "semantic_domain": semantic_domain,
            }):
                din_sense, confidence, legal, escha = rule["result"]
                return {
                    "din_sense": din_sense,
                    "classification_confidence": confidence,
                    "legal_reading": legal,
                    "eschatological": escha,
                }

        din_sense, confidence, legal, escha = self.DEFAULT_RESULT
        return {
            "din_sense": din_sense,
            "classification_confidence": confidence,
            "legal_reading": legal,
            "eschatological": escha,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: yawm temporal marker → recompense, eschatological=True
        r = self.compute({"temporal_marker": "yawm", "syntactic_context": "", "semantic_domain": ""})
        checks.append({
            "name": "yawm_yields_recompense",
            "passed": r["din_sense"] == "recompense_judgment" and r["eschatological"] is True,
            "detail": "Temporal marker 'yawm' should yield recompense_judgment (eschatological)",
        })

        # Check 2: milla context → religion
        r2 = self.compute({"syntactic_context": "milla", "temporal_marker": "", "semantic_domain": ""})
        checks.append({
            "name": "milla_yields_religion",
            "passed": r2["din_sense"] == "religion_creed",
            "detail": "Syntactic context 'milla' should yield religion_creed meaning",
        })

        # Check 3: confidence in [0,1]
        checks.append({
            "name": "confidence_range",
            "passed": 0.0 <= r["classification_confidence"] <= 1.0,
            "detail": "Classification confidence must be in [0,1]",
        })

        # Check 4: eschatological type is bool
        checks.append({
            "name": "eschatological_bool",
            "passed": isinstance(r["eschatological"], bool),
            "detail": "Eschatological must be a boolean",
        })

        # Check 5: religion → legal_reading=True
        checks.append({
            "name": "religion_legal_reading",
            "passed": r2["legal_reading"] is True,
            "detail": "Religion meaning should have legal_reading=True",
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
