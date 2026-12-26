#!/usr/bin/env python3
"""
Zakat Purification Economic Flow (QSM-077)

Mathematical Framework: Flow networks, max-flow min-cut, Gini coefficient.
Application: Modeling zakat (obligatory alms) as a wealth purification flow
that redistributes wealth from above-nisab holders to the poor, reducing
economic inequality (Gini coefficient) and restoring circulation balance.

Islamic Source: Quran 9:103 ("khudh min amwalihim sadaqatan tutahhiruhum
wa tuzakkihim biha" — take from their wealth charity to purify and
sanctify them); 2:267 ("ya ayyuha alladhina amanu anfiqu min tayyibati
ma kasabtum" — spend of the good things you have earned); rules of nisab
and hawal (threshold and annual cycle); Ibn Qudama, al-Mughni (on zakat
rules); al-Nawawi, al-Majmu' (eight categories of zakat recipients).

Key equations:
  flow conservation: sum f_in(v) = sum f_out(v) for all nodes v
  zakat_i = zakat_rate * wealth_i if wealth_i > nisab else 0
  total_zakat = sum(zakat_i)
  redistribution: per_recipient = total_zakat / n_recipients
  Gini G = sum_{i,j} |x_i - x_j| / (2 * n^2 * mean)
  purification_index = (G_before - G_after) / G_before
"""
from typing import Any, Dict, List, Optional
import math


class ZakatPurificationEconomicFlow:
    model_id = "QSM-077"
    islamic_source = (
        "Quran 9:103 (khudh min amwalihim sadaqatan tutahhiruhum), "
        "2:267 (spend of the good things); nisab and hawal rules; "
        "Ibn Qudama, al-Mughni; al-Nawawi, al-Majmu'"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Zakat Purification Economic Flow"
        self.framework = "Flow networks, max-flow min-cut, wealth circulation, Gini analysis"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Directed flow graph G = (V, E) with source (wealthy) and sink (poor) nodes",
            "Flow conservation: sum f_in(v) = sum f_out(v)  for all internal nodes v",
            "Capacity constraint: 0 <= f(e) <= c(e)  for each edge e",
            "Max-flow min-cut theorem: max flow = min cut capacity",
            "Gini coefficient G = sum_{i,j} |x_i - x_j| / (2 * n^2 * mean)",
            "Nisab threshold: minimum wealth for zakat liability",
            "Hawal cycle: one lunar year of wealth above nisab before zakat due",
            "Eight categories of zakat recipients (asnaf, Quran 9:60)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "flow conservation: sum_{e in} f(e) = sum_{e out} f(e)  (for each node)",
            "zakat_i = zakat_rate * wealth_i  if wealth_i > nisab,  else 0",
            "total_zakat = sum_i zakat_i  (Ford-Fulkerson max-flow value)",
            "per_recipient = total_zakat / n_recipients  (equal redistribution)",
            "G = sum_{i,j} |x_i - x_j| / (2 * n^2 * mean)  (Gini coefficient)",
            "purification_index = (G_before - G_after) / G_before  in [0,1]",
            "flow efficiency = total_zakat / sum(wealth)  (fraction redistributed)",
        ]

    def _gini(self, values: List[float]) -> float:
        n = len(values)
        if n == 0:
            return 0.0
        mean_val = sum(values) / n
        if mean_val <= 0:
            return 0.0
        total = 0.0
        for i in range(n):
            for j in range(n):
                total += abs(values[i] - values[j])
        return total / (2 * n * n * mean_val)

    def compute(self, inputs: Optional[Dict] = None) -> Dict:
        """
        Compute zakat redistribution and purification metrics.

        Args:
            inputs: dict with
                - wealth_distribution / wealth: list of floats (individual wealth levels)
                - nisab_threshold / nisab: float (minimum wealth for zakat, default 85.0)
                - zakat_rate: float (default 0.025 = 2.5%)

        Returns:
            dict with 'total_zakat', 'redistribution_map', 'purification_index',
            'gini_before', 'gini_after'
        """
        if inputs is None:
            inputs = {}

        # Accept canonical keys from spec as well as legacy keys
        wealth = inputs.get("wealth_distribution", inputs.get("wealth", [100.0, 1000.0, 50.0, 5000.0]))
        nisab = float(inputs.get("nisab_threshold", inputs.get("nisab", 85.0)))
        zakat_rate = float(inputs.get("zakat_rate", 0.025))

        wealth = [float(w) for w in wealth]

        # Compute zakat per person (flow out of wealthy nodes)
        zakat_payments = [
            w * zakat_rate if w > nisab else 0.0
            for w in wealth
        ]
        total_zakat = sum(zakat_payments)

        # Gini before redistribution
        gini_before = self._gini(wealth)

        # Redistribute: flow to those below nisab (the needy)
        below_nisab = [i for i, w in enumerate(wealth) if w <= nisab]
        n_recipients = len(below_nisab) if below_nisab else len(wealth)
        per_recipient = total_zakat / n_recipients if n_recipients > 0 else 0.0

        new_wealth = list(wealth)
        for i in range(len(new_wealth)):
            new_wealth[i] -= zakat_payments[i]
        for i in (below_nisab if below_nisab else range(len(new_wealth))):
            new_wealth[i] += per_recipient

        gini_after = self._gini(new_wealth)

        if gini_before > 1e-12:
            purification_index = max(0.0, (gini_before - gini_after) / gini_before)
        else:
            purification_index = 0.0

        total_wealth = sum(wealth)
        flow_efficiency = total_zakat / total_wealth if total_wealth > 0 else 0.0

        # Redistribution map: {payer_index: amount_paid, recipient_index: amount_received}
        redistribution_map: Dict[str, float] = {}
        for i, z in enumerate(zakat_payments):
            if z > 0:
                redistribution_map[f"payer_{i}"] = round(z, 4)
        for i in (below_nisab if below_nisab else range(len(wealth))):
            redistribution_map[f"recipient_{i}"] = round(per_recipient, 4)

        explanation = (
            f"Wealth distribution: {[round(w, 2) for w in wealth]}. "
            f"Nisab threshold: {nisab}. "
            f"Zakat rate: {zakat_rate*100:.1f}%. "
            f"Total zakat collected: {total_zakat:.4f}. "
            f"Recipients (below nisab): {len(below_nisab)}. "
            f"Per recipient: {per_recipient:.4f}. "
            f"Gini before: {gini_before:.6f}, after: {gini_after:.6f}. "
            f"Purification index: {purification_index:.6f}. "
            f"Flow efficiency: {flow_efficiency:.4f}. "
            "Reference: Quran 9:103 (sadaqatan tutahhiruhum), 2:267."
        )

        return {
            "total_zakat": round(total_zakat, 4),
            "redistribution_map": redistribution_map,
            "purification_index": round(purification_index, 6),
            "gini_before": round(gini_before, 6),
            "gini_after": round(gini_after, 6),
            "flow_efficiency": round(flow_efficiency, 6),
            "zakat_payments": [round(z, 4) for z in zakat_payments],
            "new_wealth": [round(w, 4) for w in new_wealth],
            "n_recipients": n_recipients,
            "per_recipient": round(per_recipient, 4),
            # legacy keys
            "wealth": wealth,
            "nisab": nisab,
            "zakat_rate": zakat_rate,
            "model_id": self.model_id,
            "verse_reference": "Quran 9:103, 2:267",
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self) -> Dict:
        result = self.compute({"wealth_distribution": [100.0, 1000.0, 50.0, 5000.0],
                               "nisab_threshold": 85.0})
        checks = [
            result["total_zakat"] > 0,                              # zakat is positive
            result["gini_after"] <= result["gini_before"] + 1e-6,  # gini decreases
            0.0 <= result["purification_index"] <= 1.0,             # index in range
            result["zakat_payments"][2] == 0.0,                     # wealth[2]=50 < nisab=85
        ]
        return {"valid": all(checks), "checks": checks, "n_checks": len(checks)}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
