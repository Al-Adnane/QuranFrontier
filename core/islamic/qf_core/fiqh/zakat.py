"""Zakat — nisab threshold, 2.5% rate, and redistribution effect.

RULE. Sources: Quran 9:103 ("take from their wealth a charity to purify
them"); the 2.5% rate on wealth above nisab (85g gold) is from core.hadith
and consensus. The Gini computation measures the redistribution the
rule actually produces — a consequence, not a decoration.
"""
from typing import Dict, List

NISAB_GOLD_GRAMS = 85.0
RATE = 0.025


class Zakat:
    kind = "RULE"
    source = "Quran 9:103; nisab/rate from core.hadith consensus"

    @staticmethod
    def _gini(values: List[float]) -> float:
        n = len(values)
        if n == 0:
            return 0.0
        mean = sum(values) / n
        if mean == 0:
            return 0.0
        diff_sum = sum(abs(a - b) for a in values for b in values)
        return diff_sum / (2 * n * n * mean)

    def compute(self, wealth: float, gold_price_per_gram: float,
                community_wealth: List[float] | None = None) -> Dict:
        if wealth < 0 or gold_price_per_gram <= 0:
            raise ValueError("wealth must be >= 0 and gold price positive")
        nisab = NISAB_GOLD_GRAMS * gold_price_per_gram
        due = RATE * wealth if wealth > nisab else 0.0

        out: Dict = {
            "nisab": round(nisab, 2),
            "obligatory": wealth > nisab,
            "zakat_due": round(due, 2),
            "rate": RATE,
            "source": self.source,
        }

        if community_wealth:
            before = list(community_wealth)
            after = [w - (RATE * w if w > nisab else 0.0) for w in before]
            g0, g1 = self._gini(before), self._gini(after)
            out["community"] = {
                "gini_before": round(g0, 6),
                "gini_after": round(g1, 6),
                "purification_index": round((g0 - g1) / g0, 6) if g0 > 0 else 0.0,
                "total_collected": round(sum(b - a for b, a in zip(before, after)), 2),
            }
        return out

    def verify(self) -> bool:
        r = self.compute(50_000, 100.0)          # nisab = 8500
        assert r["obligatory"] and r["zakat_due"] == 1250.0
        r = self.compute(5_000, 100.0)
        assert not r["obligatory"] and r["zakat_due"] == 0.0
        r = self.compute(50_000, 100.0, [1_000, 10_000, 100_000, 1_000_000])
        c = r["community"]
        assert c["gini_after"] <= c["gini_before"]   # zakat never worsens inequality
        return True
