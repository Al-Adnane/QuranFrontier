#!/usr/bin/env python3
"""BalaghaTashbihSimileStructure: Four-part simile (tashbih) structural analysis.

Tashbih (التشبيه) has four components: mushabbah (target), mushabbah bihi (source),
adaa (particle: كـ, مثل, كأن), and wajh al-shabah (ground). When adaa and wajh are
both omitted, the tashbih is 'baligh' — the most rhetorically powerful form.
"""
from typing import Any, Dict, List, Optional


class BalaghaTashbihSimileStructure:
    """Four-part simile structural model for Arabic tashbih.

    Islamic source: التشبيه وأركانه الأربعة: المشبَّه، المشبَّه به، الأداة، وجه الشبه —
    الإيضاح للقزويني
    """

    model_id = "QSM-787"
    islamic_source = (
        "التشبيه وأركانه الأربعة: المشبَّه، المشبَّه به، الأداة، وجه الشبه — "
        "الإيضاح للقزويني"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Tashbih Simile Structure"
        self.framework = (
            "4-part simile structure: source, target, vehicle, ground; "
            "semantic similarity metric"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Tashbih completeness: function of which of the 4 parts are explicit",
            "tamm: all 4 parts present; mursal: no adaa; mujmal: no wajh; baligh: no adaa+no wajh",
            "Similarity score: semantic proximity between mushabbah and mushabbah bihi",
            "Cognitive load: inversely related to explicitness of adaa and wajh",
            "Aesthetic value: 1 / (cognitive_load + 0.1)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "tamm: adaa present AND wajh present → completeness='tamm'",
            "mursal: adaa absent AND wajh present → completeness='mursal'",
            "mujmal: adaa present AND wajh absent → completeness='mujmal'",
            "baligh: adaa absent AND wajh absent → completeness='baligh' (most powerful)",
            "aesthetic_value = 1 / (cognitive_load + 0.1)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute tashbih simile structure analysis.

        Parameters
        ----------
        inputs:
            mushabbah      : str — the target/tenor being compared.
            mushabbah_bihi : str — the source/vehicle compared to.
            adaa           : str — the simile particle (empty = absent).
            wajh_al_shabah : str — the ground/point of similarity (empty = absent).

        Returns
        -------
        dict with keys:
            similarity_score: float — semantic proximity [0,1].
            completeness    : str — "tamm"|"mursal"|"mujmal"|"baligh".
            aesthetic_value : float — rhetorical beauty.
            cognitive_load  : float — effort required to interpret.
        """
        mushabbah: str = inputs.get("mushabbah", "hero")
        mushabbah_bihi: str = inputs.get("mushabbah_bihi", "lion")
        adaa: str = inputs.get("adaa", "ka")
        wajh_al_shabah: str = inputs.get("wajh_al_shabah", "bravery")

        has_adaa = bool(adaa and adaa.strip())
        has_wajh = bool(wajh_al_shabah and wajh_al_shabah.strip())

        # Completeness classification
        if has_adaa and has_wajh:
            completeness = "tamm"
            cognitive_load = 0.2
        elif not has_adaa and has_wajh:
            completeness = "mursal"
            cognitive_load = 0.4
        elif has_adaa and not has_wajh:
            completeness = "mujmal"
            cognitive_load = 0.5
        else:  # no adaa, no wajh
            completeness = "baligh"
            cognitive_load = 0.8

        # Similarity score heuristic: shared character ratio
        a = set(mushabbah.lower())
        b = set(mushabbah_bihi.lower())
        if not a or not b:
            similarity_score = 0.0
        else:
            similarity_score = len(a & b) / len(a | b)

        aesthetic_value = 1.0 / (cognitive_load + 0.1)

        return {
            "similarity_score": round(similarity_score, 4),
            "completeness": completeness,
            "aesthetic_value": round(aesthetic_value, 4),
            "cognitive_load": round(cognitive_load, 4),
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: tamm when both adaa and wajh present
        r_tamm = self.compute({
            "mushabbah": "Zayd", "mushabbah_bihi": "lion",
            "adaa": "ka", "wajh_al_shabah": "bravery"
        })
        checks.append({
            "name": "tamm_completeness",
            "passed": r_tamm["completeness"] == "tamm",
            "detail": "All 4 parts present gives tamm",
        })

        # Check 2: baligh when neither adaa nor wajh
        r_baligh = self.compute({
            "mushabbah": "Zayd", "mushabbah_bihi": "lion",
            "adaa": "", "wajh_al_shabah": ""
        })
        checks.append({
            "name": "baligh_most_powerful",
            "passed": r_baligh["completeness"] == "baligh",
            "detail": "No adaa + no wajh gives baligh",
        })

        # Check 3: baligh has highest cognitive load
        checks.append({
            "name": "baligh_highest_cognitive_load",
            "passed": r_baligh["cognitive_load"] > r_tamm["cognitive_load"],
            "detail": "Baligh requires most interpretive effort",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "التشبيه" in self.islamic_source,
            "detail": "Classical source is declared",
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
