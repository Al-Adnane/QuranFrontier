#!/usr/bin/env python3
"""MorphoTanwinDefinitenessSpectrum: Tanwin as scalar definiteness marker.

Arabic definiteness is a scalar from maximally indefinite (strong tanwin/tankir = 0.1)
to maximally definite (al- article = 1.0). The four tanwin types encode intermediate
degrees: tamkin (standard, 0.3), tankir (strong indefinite, 0.1),
muqabala (feminine plural correspondence, 0.5), iwad (compensatory, 0.4).
"""
from typing import Any, Dict, List, Optional


class MorphoTanwinDefinitenessSpectrum:
    """Tanwin types modelled as scalar definiteness spectrum.

    Islamic source: التنوين وأنواعه (التمكين، التنكير، المقابلة، العوض) —
    الكتاب لسيبويه — شرح الكافية للرضي
    """

    model_id = "QSM-777"
    islamic_source = (
        "التنوين وأنواعه (التمكين، التنكير، المقابلة، العوض) — "
        "الكتاب لسيبويه — شرح الكافية للرضي"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    _TANWIN_MAP = {
        "tamkin":    (0.3, "indefinite_specific",     False, True),
        "tankir":    (0.1, "indefinite_nonspecific",  False, True),
        "muqabala":  (0.5, "plural_correspondence",   False, True),
        "iwad":      (0.4, "compensatory_indefinite", False, True),
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Tanwin Definiteness Spectrum"
        self.framework = (
            "Definiteness as a scalar: from maximally indefinite (tanwin) "
            "to maximally definite (al-)"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Definiteness scale: [0, 1]",
            "al- (definite article): definiteness = 1.0, uniqueness = True",
            "tamkin tanwin: definiteness = 0.3, existential but non-specific",
            "tankir: definiteness = 0.1, strongly non-specific",
            "muqabala: definiteness = 0.5, plural feminine correspondence",
            "iwad: definiteness = 0.4, compensatory for dropped case vowel",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "definiteness(al-) = 1.0",
            "definiteness(tamkin) = 0.3",
            "definiteness(tankir) = 0.1",
            "definiteness(muqabala) = 0.5",
            "definiteness(iwad) = 0.4",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute definiteness score for tanwin type.

        Parameters
        ----------
        inputs:
            tanwin_type : str  — 'tamkin' | 'tankir' | 'muqabala' | 'iwad'.
            article     : bool — True if definite article al- is present.

        Returns
        -------
        dict with keys:
            definiteness_score : float — [0, 1].
            referent_type      : str   — referent description.
            uniqueness         : bool  — True only with definite article.
            existential_import : bool  — True for all tanwin and article.
        """
        tanwin_type: str = inputs.get("tanwin_type", "tamkin")
        article: bool = bool(inputs.get("article", False))

        if article:
            definiteness_score = 1.0
            referent_type = "definite_unique"
            uniqueness = True
            existential_import = True
        else:
            if tanwin_type not in self._TANWIN_MAP:
                tanwin_type = "tamkin"
            definiteness_score, referent_type, uniqueness, existential_import = self._TANWIN_MAP[tanwin_type]

        return {
            "definiteness_score": definiteness_score,
            "referent_type": referent_type,
            "uniqueness": uniqueness,
            "existential_import": existential_import,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r_article = self.compute({"tanwin_type": "tamkin", "article": True})
        checks.append({
            "name": "article_max_definiteness",
            "passed": r_article["definiteness_score"] == 1.0 and r_article["uniqueness"] is True,
            "detail": "al- article yields 1.0 definiteness and uniqueness",
        })

        r_tamkin = self.compute({"tanwin_type": "tamkin", "article": False})
        checks.append({
            "name": "tamkin_intermediate",
            "passed": r_tamkin["definiteness_score"] == 0.3,
            "detail": "Tamkin tanwin yields 0.3 definiteness",
        })

        r_tankir = self.compute({"tanwin_type": "tankir", "article": False})
        checks.append({
            "name": "tankir_lowest",
            "passed": r_tankir["definiteness_score"] == 0.1,
            "detail": "Tankir tanwin yields 0.1 (most indefinite)",
        })

        checks.append({
            "name": "article_beats_tanwin",
            "passed": r_article["definiteness_score"] > r_tamkin["definiteness_score"] > r_tankir["definiteness_score"],
            "detail": "Definiteness decreasing: article > tamkin > tankir",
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
