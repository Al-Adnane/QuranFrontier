"""Gharar — quantified contract uncertainty against juristic grades.

RULE. Sources: Quran 4:29 (trade only by mutual consent), hadith Muslim
1513 (prohibition of bay' al-gharar). Classical fiqh grades uncertainty
yasir (tolerated) / mutawassit (contested) / fahish (invalidating); the
module scores a contract's specification gap and outcome dispersion
against those grades.
"""
from typing import Dict

YASIR_MAX = 0.15
MUTAWASSIT_MAX = 0.40


class Gharar:
    kind = "RULE"
    source = "Quran 4:29; Muslim 1513"

    def compute(self, total_attributes: int, unspecified_attributes: int,
                outcome_mean: float, outcome_std: float,
                weight_specification: float = 0.5) -> Dict:
        if total_attributes <= 0:
            raise ValueError("total_attributes must be positive")
        if outcome_std < 0:
            raise ValueError("outcome_std cannot be negative")
        unspecified = max(0, min(unspecified_attributes, total_attributes))
        w = max(0.0, min(1.0, weight_specification))

        u = unspecified / total_attributes
        d = min(1.0, outcome_std / outcome_mean) if outcome_mean > 0 else 1.0
        score = w * u + (1 - w) * d

        if score <= YASIR_MAX:
            grade, verdict = "yasir", "valid_by_consensus"
        elif score <= MUTAWASSIT_MAX:
            grade, verdict = "mutawassit", "contested_between_madhabs"
        else:
            grade, verdict = "fahish", "invalid"

        return {
            "specification_gap": round(u, 6),
            "outcome_dispersion": round(d, 6),
            "gharar_score": round(score, 6),
            "grade": grade,
            "verdict": verdict,
            "thresholds": {"yasir_max": YASIR_MAX, "mutawassit_max": MUTAWASSIT_MAX},
            "source": self.source,
        }

    def verify(self) -> bool:
        full = self.compute(6, 0, 100.0, 0.0)
        assert full["grade"] == "yasir" and full["gharar_score"] == 0.0
        lottery = self.compute(4, 4, 100.0, 500.0)
        assert lottery["grade"] == "fahish" and lottery["verdict"] == "invalid"
        lo = self.compute(10, 2, 100.0, 5.0)
        hi = self.compute(10, 8, 100.0, 5.0)
        assert hi["gharar_score"] > lo["gharar_score"]
        return True
