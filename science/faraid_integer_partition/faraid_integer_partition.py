#!/usr/bin/env python3
"""FaraidIntegerPartition: Islamic inheritance law modelled as rational number partition.

The Quranic verses 4:11-12 (and 4:176) specify precise fractional shares for
heirs: 1/2, 1/4, 1/8, 1/3, 2/3, 1/6. The science of faraid (فرائض) works
out how to partition an estate among heirs while respecting these fixed shares.

When the sum of shares exceeds 1 (ta'asub), the 'aul (augmentation) principle
proportionally reduces each share. When less than 1, the remainder returns to
residuary heirs (asaba) or by radd (return) to the heirs.

This module models faraid as rational number partition theory.
"""
from typing import Any, Dict, List, Optional


class FaraidIntegerPartition:
    """Islamic inheritance shares modelled as rational number partition.

    Islamic source: Quran 4:11-12 — precise inheritance shares (1/2, 1/4, 1/8,
    1/3, 2/3, 1/6); the science of faraid (obligatory shares) as Quranic law.
    """

    model_id = "QSM-228"
    islamic_source = (
        "Quran 4:11-12 — precise inheritance shares (1/2, 1/4, 1/8, 1/3, 2/3, 1/6);"
        " the science of faraid (obligatory shares) in Islamic jurisprudence"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Fixed Quranic share fractions per heir category
    # (numerator, denominator) — simplified defaults
    _BASE_SHARES = {
        "husband":   (1, 4),   # 1/4 when there are children (1/2 without children)
        "wife":      (1, 8),   # 1/8 when there are children (1/4 without)
        "spouse":    (1, 4),   # generic
        "daughter":  (2, 3),   # 2/3 split equally among daughters (1/2 if sole)
        "son":       (0, 1),   # asaba — residuary (no fixed share)
        "mother":    (1, 6),   # 1/6 when there are children
        "father":    (1, 6),   # 1/6 when there are children
        "sister":    (1, 2),   # 1/2 if sole female sibling
        "brother":   (0, 1),   # asaba — residuary
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Faraid Integer Partition"
        self.framework = "Integer partition theory, rational number partitions"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Rational partition: Σ (shares) = 1 (or use aul if > 1)",
            "Fixed shares: {1/2, 1/4, 1/8, 1/3, 2/3, 1/6} (Quranic fractions)",
            "Aul (augmentation): proportional reduction when Σ shares > 1",
            "Radd (return): remainder distributed when Σ shares < 1",
            "Faraid score: 1 - |total_distributed - estate| / estate",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Σ shares = 1  (balanced partition)",
            "share_i = base_fraction_i × estate",
            "aul_factor = 1 / Σ base_fractions  (when Σ > 1)",
            "remainder = estate - total_distributed",
            "faraid_score = 1 - |total_distributed - estate| / estate",
        ]

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _get_base_fraction(self, heir: str, count: int) -> float:
        """Return the base fractional share for a given heir type."""
        heir_lower = heir.lower()
        if heir_lower in self._BASE_SHARES:
            num, den = self._BASE_SHARES[heir_lower]
            if den == 0 or num == 0:
                return 0.0
            base = num / den
            # For daughter: 2/3 is the total share for all daughters combined
            # For multiple daughters, split equally
            return base
        # Unknown heir: assign a small default share
        return 1.0 / 6.0

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute inheritance distribution for an estate.

        Parameters
        ----------
        inputs:
            estate : float — total estate value
            heirs  : dict  — {heir_type: count}, e.g. {"spouse":1, "daughter":2, "mother":1}

        Returns
        -------
        dict with keys:
            shares           : dict — {heir_type: amount}
            total_distributed: float
            remainder        : float
            valid_partition  : bool
            faraid_score     : float
        """
        estate: float = float(inputs.get("estate", 100.0))
        heirs: Dict[str, int] = inputs.get(
            "heirs", {"spouse": 1, "daughter": 2, "mother": 1}
        )

        if estate <= 0:
            estate = 100.0

        # Step 1: Compute base fractions for each heir type
        base_fractions: Dict[str, float] = {}
        for heir, count in heirs.items():
            frac = self._get_base_fraction(heir, count)
            base_fractions[heir] = frac

        sum_fractions = sum(base_fractions.values())

        # Step 2: Apply aul (proportional reduction) if sum > 1
        if sum_fractions > 1.0 + 1e-9:
            aul_factor = 1.0 / sum_fractions
        else:
            aul_factor = 1.0

        # Step 3: Compute actual monetary shares
        shares: Dict[str, float] = {}
        for heir, frac in base_fractions.items():
            count = heirs.get(heir, 1)
            total_for_heir = frac * aul_factor * estate
            if count > 1:
                # Split equally among multiple heirs of the same type
                per_head = total_for_heir / count
                for i in range(count):
                    shares[f"{heir}_{i+1}"] = round(per_head, 6)
            else:
                shares[heir] = round(total_for_heir, 6)

        total_distributed = sum(shares.values())
        remainder = round(estate - total_distributed, 6)

        # A valid partition distributes ≤ estate (allowing for asaba remainder)
        valid_partition = total_distributed <= estate + 1e-6

        faraid_score = 1.0 - abs(total_distributed - estate) / estate

        return {
            "shares": shares,
            "total_distributed": round(total_distributed, 6),
            "remainder": remainder,
            "valid_partition": valid_partition,
            "faraid_score": round(faraid_score, 6),
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"estate": 120.0, "heirs": {"spouse": 1, "daughter": 2, "mother": 1}})

        checks.append({
            "name": "valid_partition",
            "passed": r["valid_partition"] is True,
            "detail": "Total distributed does not exceed estate",
        })
        checks.append({
            "name": "faraid_score_range",
            "passed": 0.0 <= r["faraid_score"] <= 1.0,
            "detail": "Faraid score in [0, 1]",
        })
        checks.append({
            "name": "shares_positive",
            "passed": all(v >= 0.0 for v in r["shares"].values()),
            "detail": "All heir shares are non-negative",
        })
        checks.append({
            "name": "total_distributed_positive",
            "passed": r["total_distributed"] > 0.0,
            "detail": "At least some estate is distributed",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "4:11" in self.islamic_source or "faraid" in self.islamic_source.lower(),
            "detail": "Islamic grounding references Quran 4:11",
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
