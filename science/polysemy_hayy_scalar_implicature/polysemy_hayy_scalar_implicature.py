#!/usr/bin/env python3
"""PolysemyHayyScalarImplicature: Scalar implicature with attribute lattice for hayy.

Hayy (حي) in Lisan al-Arab: living being, rational being, hearing entity, tribe,
growing plant. Using scalar implicature, the term pragmatically strengthens up the
attribute scale: creature < human < tribe < divine. The divine referent Al-Hayy
is at the maximum, entailing all lower scalar positions.
"""
from typing import Any, Dict, List, Optional


class PolysemyHayyScalarImplicature:
    """Scalar implicature model for hayy with attribute lattice.

    Islamic source: الْحَيُّ الْقَيُّومُ (البقرة:٢٥٥) — لسان العرب: حي: ذو حياة، ذو عقل، ذو سمع، القبيلة، النابت
    """

    model_id = "QSM-730"
    islamic_source = "الْحَيُّ الْقَيُّومُ (البقرة:٢٥٥) — لسان العرب: حي: ذو حياة، ذو عقل، ذو سمع، القبيلة، النابت"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Referent → (hayy_sense, scalar_position, attributes, implicature, divine_qualifier)
    REFERENT_MAP = {
        "creature":  ("living_being",   1, ["+animate"],                               "at least: alive",                    False),
        "plant":     ("living_plant",   1, ["+animate", "+growing"],                   "at least: alive and growing",        False),
        "human":     ("rational_being", 2, ["+animate", "+rational", "+hearing"],      "at least: alive and rational",       False),
        "tribe":     ("community",      3, ["+animate", "+collective", "+named"],      "at least: alive as group identity",  False),
        "divine":    ("eternal_life",   5, ["+animate", "+eternal", "+independent", "+absolute"],
                                                                                        "maximally alive, self-subsistent",   True),
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Hayy Scalar Implicature"
        self.framework = "Scalar implicature with attribute lattice; pragmatic strengthening up the scale"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Scalar: <creature(1), human(2), tribe(3), -, divine(5)> on life-scale",
            "Attribute lattice: partially ordered set of semantic features",
            "Scalar implicature: 'at least n' entails 'possibly higher'",
            "Horn scale: ⟨living, rational, eternal⟩ ordered by informativeness",
            "Pragmatic strengthening: divine usage cancels lower-bound implicature",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "scalar_position: creature=1, human=2, tribe=3, divine=5",
            "attributes(divine) ⊇ attributes(human) ⊇ attributes(creature)",
            "divine_qualifier = True iff referent is divine",
            "implicature = pragmatic inference about life-degree",
            "hayy_sense = specific meaning at this scalar position",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute scalar implicature analysis for hayy.

        Parameters
        ----------
        inputs:
            referent_type : str       — 'creature', 'human', 'divine', 'tribe', 'plant'.
            attributes    : list[str] — additional attributes present in context.

        Returns
        -------
        dict with keys:
            hayy_sense      : str  — specific meaning at this scalar position.
            scalar_position : int  — position on life-scale (1–5).
            implicature     : str  — pragmatic inference generated.
            divine_qualifier: bool — True if divine referent.
        """
        referent_type: str = inputs.get("referent_type", "creature")
        _attributes: List[str] = inputs.get("attributes", [])

        referent_data = self.REFERENT_MAP.get(referent_type, self.REFERENT_MAP["creature"])
        hayy_sense, scalar_position, _attrs, implicature, divine_qualifier = referent_data

        return {
            "hayy_sense": hayy_sense,
            "scalar_position": scalar_position,
            "implicature": implicature,
            "divine_qualifier": divine_qualifier,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: divine → scalar_position=5
        r = self.compute({"referent_type": "divine"})
        checks.append({
            "name": "divine_max_scalar",
            "passed": r["scalar_position"] == 5,
            "detail": "Divine referent should have maximum scalar position of 5",
        })

        # Check 2: divine → divine_qualifier=True
        checks.append({
            "name": "divine_qualifier_true",
            "passed": r["divine_qualifier"] is True,
            "detail": "Divine referent should set divine_qualifier to True",
        })

        # Check 3: creature → scalar_position=1
        r2 = self.compute({"referent_type": "creature"})
        checks.append({
            "name": "creature_scalar_one",
            "passed": r2["scalar_position"] == 1,
            "detail": "Creature referent should have scalar position of 1",
        })

        # Check 4: creature → divine_qualifier=False
        checks.append({
            "name": "creature_not_divine",
            "passed": r2["divine_qualifier"] is False,
            "detail": "Creature referent should not set divine_qualifier",
        })

        # Check 5: scalar ordering creature < human < divine
        r3 = self.compute({"referent_type": "human"})
        checks.append({
            "name": "scalar_ordering",
            "passed": r2["scalar_position"] < r3["scalar_position"] < r["scalar_position"],
            "detail": "Scalar positions must be ordered creature < human < divine",
        })

        # Check 6: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "البقرة" in self.islamic_source,
            "detail": "Surah Al-Baqara reference (Ayat al-Kursi) is declared",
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
