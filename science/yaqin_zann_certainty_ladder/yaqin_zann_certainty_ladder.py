#!/usr/bin/env python3
"""YaqinZannCertaintyLadder: Epistemic probability ladder from doubt to certainty.

Yaqin (يقين) is absolute certainty; Zann (ظن) is conjecture. Islamic epistemology
defines a hierarchy of epistemic states. This module models that ladder as a Bayesian
credence system where evidence updates a prior toward yaqin. KL divergence from
certainty measures remaining epistemic distance.
"""
from typing import Any, Dict, List, Optional
import math


class YaqinZannCertaintyLadder:
    """Bayesian epistemic ladder: Shakk → Zann → Ghalaba → Ilm → Yaqin.

    Islamic source: Quran 2:4 (yaqin = certainty), 10:36 (zann does not suffice
    for truth), 49:12 (avoid zann / suspicion). Five epistemic tiers are modelled
    as credence thresholds on a probability scale.
    """

    model_id = "QSM-526"
    islamic_source = "Quran 2:4 (yaqin); 10:36 (zann insufficient); 49:12 (avoid zann)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Epistemic level thresholds (lower bound of each level)
    THRESHOLDS = {
        "shakk": 0.0,
        "zann": 0.6,
        "ghalabat_al_zann": 0.75,
        "ilm": 0.9,
        "yaqin": 0.99,
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Yaqin Zann Certainty Ladder"
        self.framework = (
            "Bayesian credence updating, epistemic probability ladder, "
            "KL divergence to certainty"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Naive Bayes update: P(H|E1..En) = P(H) * prod(P(Ei|H)) / prod(P(Ei))",
            "Credence thresholds: zann>0.6, ghalaba>0.75, ilm>0.9, yaqin>0.99",
            "KL divergence to certainty: D = -log P(H|E)",
            "Log-odds: L = log(P/(1-P))",
            "Epistemic levels: Shakk(0.5), Zann(0.6-0.7), Ghalaba(0.75-0.85), Ilm(0.9-0.95), Yaqin(→1.0)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(H|E1..En) = P(H) * Π P(Ei|H) / P(Ei)",
            "Credence thresholds: zann > 0.6, ghalaba > 0.75, ilm > 0.9, yaqin > 0.99",
            "KL divergence to certainty: D = -log P(H|E)",
            "Log-odds ratio: LOR = log(P(H|E) / (1 - P(H|E)))",
            "Evidence lift per item: lift_i = log(s_i) where s_i is evidence strength",
        ]

    def _classify_level(self, credence: float) -> str:
        """Classify a credence value into an epistemic level."""
        if credence >= self.THRESHOLDS["yaqin"]:
            return "yaqin"
        elif credence >= self.THRESHOLDS["ilm"]:
            return "ilm"
        elif credence >= self.THRESHOLDS["ghalabat_al_zann"]:
            return "ghalabat_al_zann"
        elif credence >= self.THRESHOLDS["zann"]:
            return "zann"
        else:
            return "shakk"

    def _bayesian_update(self, prior: float, evidence_strengths: List[float]) -> float:
        """Naive Bayes credence update using evidence strengths as likelihood ratios."""
        # Treat each evidence strength as P(E|H); assume P(E|~H) = 1 - strength
        # Update in log-odds space for numerical stability
        if prior <= 0:
            prior = 1e-9
        if prior >= 1:
            prior = 1 - 1e-9

        log_odds = math.log(prior / (1.0 - prior))
        for s in evidence_strengths:
            s = max(1e-9, min(1 - 1e-9, s))
            # Likelihood ratio: P(E|H)/P(E|~H) = s/(1-s)
            log_odds += math.log(s / (1.0 - s))

        # Convert back to probability
        return 1.0 / (1.0 + math.exp(-log_odds))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Bayesian credence update and classify epistemic level.

        Parameters
        ----------
        inputs:
            prior             : float      -- initial credence (default 0.5).
            evidence_strengths: List[float] -- P(E|H) for each evidence item.
            n_evidence        : int        -- number of evidence items (used if
                                             evidence_strengths is shorter).

        Returns
        -------
        dict with keys:
            posterior_credence : updated credence after all evidence.
            epistemic_level    : named level on the certainty ladder.
            kl_to_certainty    : KL divergence from posterior to certain belief.
            log_odds           : log-odds of the posterior.
            trajectory         : credence after each evidence item.
            level_trajectory   : epistemic level after each evidence item.
        """
        prior: float = float(inputs.get("prior", 0.5))
        evidence_strengths: List[float] = list(inputs.get("evidence_strengths", [0.7, 0.8, 0.9, 0.95]))
        n_evidence: int = int(inputs.get("n_evidence", len(evidence_strengths)))

        # Truncate or extend evidence list to n_evidence
        if len(evidence_strengths) < n_evidence:
            last = evidence_strengths[-1] if evidence_strengths else 0.7
            evidence_strengths = evidence_strengths + [last] * (n_evidence - len(evidence_strengths))
        evidence_strengths = evidence_strengths[:n_evidence]

        prior = max(1e-9, min(1 - 1e-9, prior))

        # Build trajectory
        trajectory: List[float] = [prior]
        level_trajectory: List[str] = [self._classify_level(prior)]

        current = prior
        for s in evidence_strengths:
            current = self._bayesian_update(current, [s])
            trajectory.append(current)
            level_trajectory.append(self._classify_level(current))

        posterior = current
        kl_to_certainty = -math.log(max(1e-15, posterior))

        if posterior <= 0 or posterior >= 1:
            log_odds = float("inf") if posterior >= 1 else float("-inf")
        else:
            log_odds = math.log(posterior / (1.0 - posterior))

        return {
            "posterior_credence": posterior,
            "epistemic_level": self._classify_level(posterior),
            "kl_to_certainty": kl_to_certainty,
            "log_odds": log_odds,
            "trajectory": trajectory,
            "level_trajectory": level_trajectory,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: strong evidence from 0.5 prior raises credence
        r1 = self.compute({"prior": 0.5, "evidence_strengths": [0.9, 0.95, 0.99], "n_evidence": 3})
        checks.append({
            "name": "evidence_raises_credence",
            "passed": r1["posterior_credence"] > 0.5,
            "detail": "Strong evidence raises credence above prior",
        })

        # Check 2: yaqin reached with very strong evidence
        r2 = self.compute({"prior": 0.5, "evidence_strengths": [0.999] * 10, "n_evidence": 10})
        checks.append({
            "name": "yaqin_reachable",
            "passed": r2["epistemic_level"] == "yaqin",
            "detail": "Repeated strong evidence reaches yaqin level",
        })

        # Check 3: KL divergence is positive
        checks.append({
            "name": "kl_positive",
            "passed": r1["kl_to_certainty"] > 0,
            "detail": "KL divergence to certainty is positive for non-certain belief",
        })

        # Check 4: trajectory length matches n_evidence + 1
        r3 = self.compute({"prior": 0.5, "evidence_strengths": [0.7, 0.8], "n_evidence": 2})
        checks.append({
            "name": "trajectory_length",
            "passed": len(r3["trajectory"]) == 3,
            "detail": "Trajectory has prior + one entry per evidence item",
        })

        # Check 5: Islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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
