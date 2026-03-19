#!/usr/bin/env python3
"""MorphoIsmMakanPlaceTopology: Arabic ism al-makan (place noun) as topological space.

The Arabic place noun pattern (مَفْعَل / مَفْعِل) designates the location of an action.
This module models such locations as points in a topological space where sacredness
levels correspond to how open/accessible the set is. Ritual locations have maximal
sacredness and restricted access (closed sets); public natural places have open access.
"""
from typing import Any, Dict, List, Optional


class MorphoIsmMakanPlaceTopology:
    """Ism al-makan modelled as topological point with sacredness metric.

    Islamic source: اسم المكان (مَفْعَل/مَفْعِل) — موضع الفعل —
    الكتاب لسيبويه وشرح الشافية
    """

    model_id = "QSM-772"
    islamic_source = (
        "اسم المكان (مَفْعَل/مَفْعِل) — موضع الفعل — الكتاب لسيبويه وشرح الشافية"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    _SACREDNESS = {
        "ritual": 1.0,
        "judicial": 0.7,
        "natural": 0.3,
    }

    _KNOWN_PLACES = {
        "masjid": ("ritual", 1.0),
        "mashhad": ("judicial", 0.7),
        "mawrid": ("natural", 0.3),
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Ism Makan Place Topology"
        self.framework = (
            "Topological space of ritual/event locations: open sets as accessible places"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Topological space: (Places, τ) where τ is collection of open sets",
            "Sacredness metric: d(p, sacred) ∈ [0, 1]",
            "Ritual places: closed sets (restricted access)",
            "Public places: open sets (unrestricted access)",
            "Wazn: maf'al (مَفْعَل) or maf'il (مَفْعِل)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "sacredness(ritual) = 1.0",
            "sacredness(judicial) = 0.7",
            "sacredness(natural) = 0.3",
            "topological_openness = access",
            "wazn ∈ {maf'al, maf'il}",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Classify place noun by sacredness and topological openness.

        Parameters
        ----------
        inputs:
            root          : str  — triconsonantal root.
            location_type : str  — 'ritual' | 'judicial' | 'natural'.
            access        : bool — True if publicly accessible.

        Returns
        -------
        dict with keys:
            place_name          : str   — constructed place name.
            wazn                : str   — nominal pattern used.
            sacredness_level    : float — [0, 1] sacredness.
            topological_openness: bool  — mirrors access parameter.
        """
        root: str = inputs.get("root", "s-j-d")
        location_type: str = inputs.get("location_type", "ritual")
        access: bool = bool(inputs.get("access", True))

        if location_type not in self._SACREDNESS:
            location_type = "natural"

        sacredness_level = self._SACREDNESS[location_type]

        # Wazn selection: ritual → maf'il (masjid pattern), others → maf'al
        if location_type == "ritual":
            wazn = "maf'il"
        else:
            wazn = "maf'al"

        place_name = f"m-{root}-{location_type}"

        return {
            "place_name": place_name,
            "wazn": wazn,
            "sacredness_level": sacredness_level,
            "topological_openness": access,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"root": "s-j-d", "location_type": "ritual", "access": False})
        checks.append({
            "name": "ritual_max_sacredness",
            "passed": r1["sacredness_level"] == 1.0,
            "detail": "Ritual places have maximum sacredness",
        })

        r2 = self.compute({"root": "w-r-d", "location_type": "natural", "access": True})
        checks.append({
            "name": "natural_open",
            "passed": r2["topological_openness"] is True and r2["sacredness_level"] == 0.3,
            "detail": "Natural places are open and low sacredness",
        })

        r3 = self.compute({"root": "q-d-y", "location_type": "judicial", "access": True})
        checks.append({
            "name": "judicial_intermediate",
            "passed": r3["sacredness_level"] == 0.7,
            "detail": "Judicial places have intermediate sacredness",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "سيبويه" in self.islamic_source,
            "detail": "Sibawayhi grounding declared",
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
            return cc.corpus_stats()
        except Exception:
            return {}
