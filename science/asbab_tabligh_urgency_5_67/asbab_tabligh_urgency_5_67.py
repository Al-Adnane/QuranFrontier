#!/usr/bin/env python3
"""AsbabTablighUrgency567: Message propagation urgency model (QSM-748).

Occasion of Revelation: Al-Maidah 5:67. The Prophet (peace be upon him) was
commanded to convey what was revealed without delay, with divine protection
guaranteed. Modelled as an information-decay model where urgency diminishes
exponentially with delay, making immediate propagation the absolute imperative.
"""
import math
from typing import Any, Dict, List, Optional


class AsbabTablighUrgency567:
    """Information-decay urgency model for prophetic message propagation.

    Islamic source: أسباب نزول المائدة:٦٧ — أمر النبي ﷺ بالتبليغ بما أُنزل
    دون تأخير — أسباب النزول للواحدي.
    """

    model_id = "QSM-748"
    islamic_source = (
        "أسباب نزول المائدة:٦٧ — أمر النبي ﷺ بالتبليغ بما أُنزل دون تأخير "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    DECAY_CONSTANT = 30.0  # days

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Tabligh Urgency 5:67"
        self.framework = "Message propagation urgency: information decay model if delayed"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Decay model: U(t) = C × exp(-t/τ) where τ = 30 days",
            "Information loss: IL = 1 - U(t)",
            "Reach decay: RD = exp(-delay/τ) × audience_size",
            "Imperative threshold: |U| > 0.9 → 'absolute' urgency",
            "Total impact: I = message_criticality × audience_size × exp(-delay/τ)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "urgency_score = message_criticality * exp(-delay_days / 30)",
            "information_loss = 1 - urgency_score",
            "reach_decay = exp(-delay_days / 30)",
            "imperative_strength = 'absolute' if urgency_score > 0.9 else 'high'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute urgency and decay metrics for message propagation.

        Parameters
        ----------
        inputs:
            delay_days         : float — days of delay before propagation.
            audience_size      : int   — number of intended recipients.
            message_criticality: float — importance of the message [0, 1].

        Returns
        -------
        dict with keys:
            urgency_score       : float — current urgency level [0, 1].
            information_loss    : float — fraction of urgency lost [0, 1].
            reach_decay         : float — decay factor for audience reach.
            imperative_strength : str   — 'absolute', 'high', or 'moderate'.
        """
        delay_days: float = max(0.0, float(inputs.get("delay_days", 0.0)))
        _audience_size: int = max(1, int(inputs.get("audience_size", 1000)))
        message_criticality: float = float(inputs.get("message_criticality", 1.0))

        message_criticality = max(0.0, min(1.0, message_criticality))

        urgency_score = message_criticality * math.exp(-delay_days / self.DECAY_CONSTANT)
        information_loss = 1.0 - urgency_score
        reach_decay = math.exp(-delay_days / self.DECAY_CONSTANT)

        if urgency_score > 0.9:
            imperative_strength = "absolute"
        elif urgency_score > 0.6:
            imperative_strength = "high"
        else:
            imperative_strength = "moderate"

        return {
            "urgency_score": urgency_score,
            "information_loss": information_loss,
            "reach_decay": reach_decay,
            "imperative_strength": imperative_strength,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_immediate = self.compute({"delay_days": 0.0, "message_criticality": 1.0})
        r_delayed = self.compute({"delay_days": 30.0, "message_criticality": 1.0})

        # Check 1: no delay gives maximum urgency
        checks.append({
            "name": "immediate_max_urgency",
            "passed": abs(r_immediate["urgency_score"] - 1.0) < 1e-9,
            "detail": "No delay yields urgency equal to message criticality",
        })

        # Check 2: delay reduces urgency
        checks.append({
            "name": "delay_reduces_urgency",
            "passed": r_delayed["urgency_score"] < r_immediate["urgency_score"],
            "detail": "Delay reduces urgency exponentially",
        })

        # Check 3: immediate is absolute imperative
        checks.append({
            "name": "immediate_absolute",
            "passed": r_immediate["imperative_strength"] == "absolute",
            "detail": "Immediate propagation has absolute imperative",
        })

        # Check 4: information_loss + urgency_score = 1
        checks.append({
            "name": "loss_plus_urgency_unity",
            "passed": abs(r_delayed["urgency_score"] + r_delayed["information_loss"] - 1.0) < 1e-9,
            "detail": "Information loss and urgency are complementary",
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
                return {'asbab': cc.get_asbab(verse_key)}
            return {'asbab': {}}
        except Exception:
            return {}
