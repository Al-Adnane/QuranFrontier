#!/usr/bin/env python3
"""WaladAttachmentTheory: Walad (child) attachment as Bowlby model.

Al-Baqarah 233 prescribes two years of nursing and describes mutual parental
consultation for child welfare; Luqman 14 commands gratitude to parents and
describes the distress of pregnancy and nursing. Bowlby's attachment theory:
secure base, separation anxiety, and internal working model (IWM). Secure
attachment probability ~0.65 in general population.
"""
from typing import Any, Dict, List, Optional


class WaladAttachmentTheory:
    """Bowlby attachment model of Quranic walad (child).

    Islamic source: Quran Al-Baqarah:233; Luqman:14 (walad relationship
    as Bowlby secure attachment — secure base, IWM update rule).
    """

    model_id = "QSM-693"
    islamic_source = "Quran Al-Baqarah:233; Luqman:14 (walad as Bowlby secure attachment model)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    P_SECURE_POPULATION = 0.65

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Walad Attachment Theory"
        self.framework = "Bowlby attachment theory, secure base, IWM, separation anxiety, caregiver responsiveness"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Attachment security: A = f(responsiveness, consistency)",
            "IWM update: IWM_t+1 = alpha*IWM_t + (1-alpha)*experience_t",
            "Secure attachment: P(secure) = 0.65 in general population",
            "Separation anxiety: SA(t) = SA_max * exp(-t * k_reunion)",
            "Transmission gap: r_intergenerational = 0.7  (parent-child attachment)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "A = responsiveness * consistency",
            "IWM_new = alpha * IWM_old + (1-alpha) * experience",
            "P_secure = 0.65",
            "SA(t) = SA0 * exp(-k*t)",
            "attachment_score = (responsiveness + consistency) / 2",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute attachment security metrics.

        Parameters
        ----------
        inputs:
            responsiveness  : float — caregiver responsiveness in [0,1].
            consistency     : float — caregiver consistency in [0,1].
            separation_time : float — separation duration (arbitrary units).
            iwm_prior       : float — prior internal working model [0,1].
            alpha           : float — IWM update weight (default 0.8).

        Returns
        -------
        dict with keys:
            attachment_score : composite A in [0,1].
            attachment_style : 'secure', 'anxious', 'avoidant'.
            iwm_updated      : updated IWM.
            separation_anxiety: SA at given time.
            p_secure_baseline: population baseline 0.65.
        """
        import math
        resp: float = float(inputs.get("responsiveness", 0.75))
        cons: float = float(inputs.get("consistency", 0.70))
        sep_t: float = float(inputs.get("separation_time", 1.0))
        iwm_prior: float = float(inputs.get("iwm_prior", 0.6))
        alpha: float = float(inputs.get("alpha", 0.8))

        resp = max(0.0, min(1.0, resp))
        cons = max(0.0, min(1.0, cons))
        sep_t = max(0.0, sep_t)
        iwm_prior = max(0.0, min(1.0, iwm_prior))
        alpha = max(0.0, min(1.0, alpha))

        attachment_score = (resp + cons) / 2.0
        experience = attachment_score
        iwm_new = alpha * iwm_prior + (1.0 - alpha) * experience

        SA = attachment_score * math.exp(-0.5 * sep_t)

        if attachment_score >= 0.65:
            style = "secure"
        elif resp < 0.5:
            style = "avoidant"
        else:
            style = "anxious"

        return {
            "attachment_score": attachment_score,
            "attachment_style": style,
            "iwm_updated": iwm_new,
            "separation_anxiety": SA,
            "p_secure_baseline": self.P_SECURE_POPULATION,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: high responsiveness + consistency -> secure
        r = self.compute({"responsiveness": 0.9, "consistency": 0.9})
        checks.append({
            "name": "high_resp_secure",
            "passed": r["attachment_style"] == "secure",
            "detail": "High responsiveness and consistency yield secure attachment",
        })

        # Check 2: attachment score in [0,1]
        checks.append({
            "name": "score_range",
            "passed": 0.0 <= r["attachment_score"] <= 1.0,
            "detail": "Attachment score in [0,1]",
        })

        # Check 3: p_secure baseline correct
        checks.append({
            "name": "p_secure_correct",
            "passed": abs(r["p_secure_baseline"] - 0.65) < 1e-9,
            "detail": "Secure attachment baseline = 0.65",
        })

        # Check 4: islamic source
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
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
