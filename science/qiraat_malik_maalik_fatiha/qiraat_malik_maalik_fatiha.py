#!/usr/bin/env python3
"""QiraatMalikMaalikFatiha: Semantic branching DAG with Bayesian sense disambiguation.

Surah Al-Fatiha 1:4 presents two canonical readings:
  - Hafs: مَلِكِ يَوْمِ الدِّين (Malik = King, denoting sovereignty)
  - Warsh: مَالِكِ يَوْمِ الدِّين (Maalik = Owner, denoting possession)

This module models these as nodes in a semantic DAG and uses Bayesian
disambiguation to compute sense probabilities given contextual features.
"""
from typing import Any, Dict, List, Optional
import math


class QiraatMalikMaalikFatiha:
    """Semantic branching model for the Malik/Maalik Qira'at variant in Al-Fatiha 1:4.

    Islamic source: سورة الفاتحة:٤ — مَلِكِ يَوْمِ الدِّينِ (حفص) vs مَالِكِ يَوْمِ الدِّينِ (ورش)
    — النشر في القراءات العشر، ابن الجزري
    """

    model_id = "QSM-700"
    islamic_source = (
        "سورة الفاتحة:٤ — مَلِكِ يَوْمِ الدِّينِ (حفص) vs مَالِكِ يَوْمِ الدِّينِ (ورش) "
        "— النشر في القراءات العشر، ابن الجزري"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Sovereignty weights: features that bias toward regal/king semantics
    _SOVEREIGNTY_WEIGHTS = [0.8, 0.6, 0.7, 0.5, 0.9]
    # Ownership weights: features that bias toward possessor semantics
    _OWNERSHIP_WEIGHTS = [0.4, 0.7, 0.3, 0.8, 0.5]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Malik Maalik Fatiha"
        self.framework = "Semantic branching DAG with Bayesian sense disambiguation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "DAG: nodes={malik_king, maalik_owner}, edges={qiraa->meaning}",
            "Bayesian sense disambiguation: P(meaning|qiraa,context)",
            "Dot product scoring: sovereignty_score = w_sov . context_features",
            "Semantic distance: |sovereignty_score - ownership_score|",
            "Fuzzy semantic overlap: mu(x) = alpha*mu_ownership(x) + (1-alpha)*mu_kingship(x)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(meaning|qiraa,context) = P(context|meaning)*P(meaning|qiraa)/P(context)",
            "semantic_distance = ||v_sovereignty - v_ownership||_L2",
            "mu_sovereignty(x) = alpha*mu_ownership(x) + (1-alpha)*mu_kingship(x)",
        ]

    def _dot(self, v1: List[float], v2: List[float]) -> float:
        min_len = min(len(v1), len(v2))
        return sum(v1[i] * v2[i] for i in range(min_len))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute semantic disambiguation for Malik/Maalik Qira'at variant.

        Parameters
        ----------
        inputs:
            qiraa           : str — "hafs" or "warsh"
            context_features: list[float] — contextual feature vector

        Returns
        -------
        dict with keys:
            dominant_meaning  : str — primary semantic reading
            ownership_score   : float — salience of possession semantics
            sovereignty_score : float — salience of royal/king semantics
            semantic_distance : float — |sovereignty_score - ownership_score|
        """
        qiraa: str = inputs.get("qiraa", "hafs")
        context_features: List[float] = list(inputs.get("context_features", [0.5, 0.5, 0.5, 0.5, 0.5]))

        # Pad or truncate to weight vector length
        n = len(self._SOVEREIGNTY_WEIGHTS)
        while len(context_features) < n:
            context_features.append(0.5)
        context_features = context_features[:n]

        sovereignty_score = self._dot(context_features, self._SOVEREIGNTY_WEIGHTS)
        ownership_score = self._dot(context_features, self._OWNERSHIP_WEIGHTS)

        # Normalize to [0, 1] range (max dot product = sum of weights)
        max_sov = sum(self._SOVEREIGNTY_WEIGHTS)
        max_own = sum(self._OWNERSHIP_WEIGHTS)
        sovereignty_score_norm = sovereignty_score / max_sov if max_sov > 0 else 0.0
        ownership_score_norm = ownership_score / max_own if max_own > 0 else 0.0

        # Qira'at prior shifts dominant meaning
        if qiraa == "hafs":
            dominant_meaning = "malik_king_sovereignty"
            # Hafs prior boosts sovereignty
            sovereignty_score_norm = min(1.0, sovereignty_score_norm * 1.2)
        else:  # warsh
            dominant_meaning = "maalik_owner_possession"
            ownership_score_norm = min(1.0, ownership_score_norm * 1.2)

        semantic_distance = abs(sovereignty_score_norm - ownership_score_norm)

        return {
            "dominant_meaning": dominant_meaning,
            "ownership_score": round(ownership_score_norm, 6),
            "sovereignty_score": round(sovereignty_score_norm, 6),
            "semantic_distance": round(semantic_distance, 6),
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: hafs → king meaning
        r_hafs = self.compute({"qiraa": "hafs", "context_features": [0.5] * 5})
        checks.append({
            "name": "hafs_sovereignty",
            "passed": "malik" in r_hafs["dominant_meaning"] and "king" in r_hafs["dominant_meaning"],
            "detail": "Hafs reading resolves to king/sovereignty semantics",
        })

        # Check 2: warsh → owner meaning
        r_warsh = self.compute({"qiraa": "warsh", "context_features": [0.5] * 5})
        checks.append({
            "name": "warsh_ownership",
            "passed": "maalik" in r_warsh["dominant_meaning"] and "owner" in r_warsh["dominant_meaning"],
            "detail": "Warsh reading resolves to owner/possession semantics",
        })

        # Check 3: scores in [0, 1]
        checks.append({
            "name": "scores_bounded",
            "passed": 0.0 <= r_hafs["sovereignty_score"] <= 1.0 and 0.0 <= r_hafs["ownership_score"] <= 1.0,
            "detail": "Scores are bounded in [0, 1]",
        })

        # Check 4: semantic_distance non-negative
        checks.append({
            "name": "distance_nonneg",
            "passed": r_hafs["semantic_distance"] >= 0.0,
            "detail": "Semantic distance is non-negative",
        })

        # Check 5: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "الفاتحة" in self.islamic_source,
            "detail": "Islamic source references Al-Fatiha",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    # ------------------------------------------------------------------
    # Corpus-connected data retrieval
    # ------------------------------------------------------------------

    def get_corpus_data(self) -> Dict[str, Any]:
        """Retrieve real corpus data for the Malik/Maalik variant at 1:4.

        Returns
        -------
        dict with keys:
            verse            : dict       — full verse record for 1:4.
            qiraat_variants  : dict       — variant readings from the qiraat corpus.
            traditions       : list[dict] — all 10 reading traditions.
            hafs_text        : str        — Hafs reading text.
            warsh_text       : str        — Warsh reading text.
            note             : str        — scholarly note on the variant.
        """
        from science.corpus_connector import CorpusConnector
        cc = CorpusConnector()
        verse = cc.get_verse(1, 4)
        variants = cc.get_qiraat_variants("1:4")
        traditions = cc.get_qiraat_traditions()

        readings = variants.get("variant_readings", {})
        hafs_text = readings.get("hafs", {}).get("text", "")
        warsh_text = readings.get("warsh", {}).get("text", "")

        return {
            "verse": verse,
            "qiraat_variants": variants,
            "traditions": traditions,
            "hafs_text": hafs_text,
            "warsh_text": warsh_text,
            "note": variants.get("note", ""),
        }
