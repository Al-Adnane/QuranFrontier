#!/usr/bin/env python3
"""QiraatTabayyanuTathabbatu: Epistemic modality in dynamic epistemic logic.

Surah Al-Hujurat 49:6 has two canonical readings:
  - Hafs: فَتَبَيَّنُوا (tabayyanu) — clarify/seek information (open epistemic search)
  - Warsh: فَتَثَبَّتُوا (tathabbatu) — stabilize/verify (confirmation-focused)

tabayyanu models open verification: maximizes information gain.
tathabbatu models careful confirmation: consolidates existing evidence.
"""
from typing import Any, Dict, List, Optional


class QiraatTabayyanuTathabbatu:
    """Epistemic modality model for tabayyanu/tathabbatu in Al-Hujurat 49:6.

    Islamic source: سورة الحجرات:٦ — فَتَبَيَّنُوا (حفص) vs فَتَثَبَّتُوا (ورش) — النشر في القراءات العشر
    """

    model_id = "QSM-702"
    islamic_source = (
        "سورة الحجرات:٦ — فَتَبَيَّنُوا (حفص: تحقق المعلومة) vs فَتَثَبَّتُوا (ورش: التثبت والتأني) "
        "— النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Tabayyanu Tathabbatu Hujurat"
        self.framework = "Epistemic modality: verification vs confirmation in dynamic epistemic logic"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Dynamic epistemic logic: K_a phi — agent a knows phi",
            "Information gain: IG = H(prior) - H(posterior|evidence)",
            "Tabayyanu: open evidence search (maximizes IG)",
            "Tathabbatu: confirmation-biased (stabilizes posterior)",
            "Confidence update: conf = min(1.0, strength + confirmation_bonus)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "I(tabayyanu) = H(prior) - H(posterior|new_evidence)",
            "I(tathabbatu) = H(prior) - H(posterior|confirming_evidence)",
            "IG = H(Y) - H(Y|X)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute epistemic properties for tabayyanu/tathabbatu reading.

        Parameters
        ----------
        inputs:
            reading         : str   — "tabayyanu" or "tathabbatu"
            evidence_strength: float — strength of available evidence [0, 1]
            time_available  : float — time for deliberation (unused in scoring but returned)

        Returns
        -------
        dict with keys:
            action          : str   — epistemic action taken
            epistemic_state : str   — description of resulting knowledge state
            information_gain: float — bits of information gained
            confidence      : float — posterior confidence [0, 1]
        """
        reading: str = inputs.get("reading", "tabayyanu")
        evidence_strength: float = float(inputs.get("evidence_strength", 0.5))
        time_available: float = float(inputs.get("time_available", 1.0))

        # Clamp evidence_strength to [0, 1]
        evidence_strength = max(0.0, min(1.0, evidence_strength))

        if reading == "tabayyanu":
            action = "seek_clarification"
            epistemic_state = "open_information_search"
            information_gain = evidence_strength * 1.0
            confidence = min(1.0, evidence_strength)
        else:  # tathabbatu
            action = "stabilize_and_verify"
            epistemic_state = "confirmation_biased_consolidation"
            information_gain = evidence_strength * 0.6
            confidence = min(1.0, evidence_strength + 0.2)

        return {
            "action": action,
            "epistemic_state": epistemic_state,
            "information_gain": round(information_gain, 6),
            "confidence": round(confidence, 6),
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: tabayyanu gains more info than tathabbatu at same evidence
        r_tab = self.compute({"reading": "tabayyanu", "evidence_strength": 0.8})
        r_tha = self.compute({"reading": "tathabbatu", "evidence_strength": 0.8})
        checks.append({
            "name": "tabayyanu_higher_ig",
            "passed": r_tab["information_gain"] > r_tha["information_gain"],
            "detail": "Tabayyanu gains more information than tathabbatu",
        })

        # Check 2: tathabbatu has higher confidence (confirmation bonus)
        checks.append({
            "name": "tathabbatu_higher_confidence",
            "passed": r_tha["confidence"] >= r_tab["confidence"],
            "detail": "Tathabbatu yields equal or higher confidence via confirmation bonus",
        })

        # Check 3: information_gain in [0, 1]
        checks.append({
            "name": "ig_bounded",
            "passed": 0.0 <= r_tab["information_gain"] <= 1.0,
            "detail": "Information gain is bounded in [0, 1]",
        })

        # Check 4: confidence in [0, 1]
        checks.append({
            "name": "confidence_bounded",
            "passed": 0.0 <= r_tab["confidence"] <= 1.0 and 0.0 <= r_tha["confidence"] <= 1.0,
            "detail": "Confidence values are bounded in [0, 1]",
        })

        # Check 5: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "الحجرات" in self.islamic_source,
            "detail": "Islamic source references Al-Hujurat",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os, re
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            src = getattr(self, 'islamic_source', '')
            m = re.search(r'(\d+):(\d+)', src)
            if m:
                verse_key = f"{m.group(1)}:{m.group(2)}"
                return {'qiraat_variants': cc.get_qiraat_variants(verse_key)}
            return {'qiraat_variants': cc.get_qiraat_variants('1:1')}
        except Exception:
            return {}
