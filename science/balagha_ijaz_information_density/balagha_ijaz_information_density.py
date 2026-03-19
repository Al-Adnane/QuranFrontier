#!/usr/bin/env python3
"""BalaghaIjazInformationDensity: Information density for Quranic ijaz (conciseness).

Ijaz (الإيجاز) is the rhetorical compression of maximum meaning into minimum words.
Two types: ijaz al-qasr (intrinsic density, no deletion) and ijaz al-hadhf (ellipsis,
recoverable deletion). Miracle index = density × recoverability.
"""
from typing import Any, Dict, List, Optional


class BalaghaIjazInformationDensity:
    """Information-density model for Arabic ijaz (conciseness) rhetoric.

    Islamic source: الإيجاز وأقسامه: إيجاز القصر وإيجاز الحذف —
    الإيضاح للقزويني، دلائل الإعجاز للجرجاني
    """

    model_id = "QSM-795"
    islamic_source = (
        "الإيجاز وأقسامه: إيجاز القصر وإيجاز الحذف — "
        "الإيضاح للقزويني، دلائل الإعجاز للجرجاني"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Ijaz Information Density"
        self.framework = (
            "Information density: meaning/word ratio; compression beyond Shannon minimum"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Density: d = meanings / words",
            "Compression type: qasr (maximum meaning, minimum words) vs hadhf (ellipsis)",
            "Recoverability: fraction of deleted elements recoverable from context",
            "Miracle index: MI = density × recoverability",
            "Shannon comparison: ijaz achieves density >> 1.0 (super-compression)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "density = meanings / words",
            "compression_type = 'qasr' if deleted_element=='' else 'hadhf'",
            "recoverability = 1.0 if recovery_possible else 0.5",
            "miracle_index = density * recoverability",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute ijaz information density metrics.

        Parameters
        ----------
        inputs:
            words           : int — number of words in the expression.
            meanings        : int — number of meanings encoded.
            deleted_element : str — the elided element (empty = no deletion).
            recovery_possible: bool — whether deleted element is recoverable.

        Returns
        -------
        dict with keys:
            density         : float — meanings per word.
            compression_type: str — "qasr" or "hadhf".
            recoverability  : float — recovery score [0,1].
            miracle_index   : float — density × recoverability.
        """
        words: int = int(inputs.get("words", 3))
        meanings: int = int(inputs.get("meanings", 7))
        deleted_element: str = inputs.get("deleted_element", "")
        recovery_possible: bool = bool(inputs.get("recovery_possible", True))

        if words <= 0:
            words = 1
        if meanings <= 0:
            meanings = 1

        density = meanings / words

        if deleted_element and deleted_element.strip():
            compression_type = "hadhf"
        else:
            compression_type = "qasr"

        recoverability = 1.0 if recovery_possible else 0.5
        miracle_index = density * recoverability

        return {
            "density": round(density, 4),
            "compression_type": compression_type,
            "recoverability": recoverability,
            "miracle_index": round(miracle_index, 4),
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: density = meanings/words
        r = self.compute({"words": 2, "meanings": 6})
        checks.append({
            "name": "density_ratio",
            "passed": abs(r["density"] - 3.0) < 1e-6,
            "detail": "density = meanings / words = 6/2 = 3.0",
        })

        # Check 2: hadhf when deleted_element present
        r_hadhf = self.compute({"deleted_element": "the subject", "recovery_possible": True})
        checks.append({
            "name": "hadhf_when_deleted",
            "passed": r_hadhf["compression_type"] == "hadhf",
            "detail": "Non-empty deleted_element gives hadhf type",
        })

        # Check 3: qasr when no deleted_element
        r_qasr = self.compute({"deleted_element": ""})
        checks.append({
            "name": "qasr_when_no_deletion",
            "passed": r_qasr["compression_type"] == "qasr",
            "detail": "Empty deleted_element gives qasr type",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "الإيجاز" in self.islamic_source,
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
