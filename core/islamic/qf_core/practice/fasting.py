"""Ramadan fasting — glucose-to-ketone metabolic switch timing.

PRACTICE. Ramadan requires a daily dry fast (Quran 2:183-187) of ~11-19
hours depending on latitude and season. The transition from glucose to
ketone metabolism is well-documented physiology; predicting when it
occurs informs suhoor/iftar nutrition and clinical guidance (diabetics,
athletes) during the month.
"""
import math
from typing import Dict


class FastingMetabolism:
    kind = "PRACTICE"
    source = "Quran 2:183-187; hepatic glycogen depletion physiology"

    def compute(self, fasting_hours: float,
                glycogen_start_g: float = 100.0) -> Dict:
        if fasting_hours < 0:
            raise ValueError("fasting_hours must be >= 0")

        # Hepatic glycogen depletes ~roughly linearly at rest, ~7-10 g/h
        depletion_rate = 8.0
        glycogen = max(0.0, glycogen_start_g - depletion_rate * fasting_hours)

        # Blood glucose proxy falls as glycogen runs down (mM)
        glucose_mM = 4.0 + 1.5 * (glycogen / glycogen_start_g)

        # Logistic probability of being in ketosis, centred at ~4.0 mM
        p_ketosis = 1 / (1 + math.exp((glucose_mM - 4.0) / 0.4))

        if fasting_hours < 8:
            phase = "fed_glucose"
        elif fasting_hours < 16:
            phase = "post_absorptive_transition"
        else:
            phase = "ketosis_onset"

        return {
            "fasting_hours": fasting_hours,
            "glycogen_remaining_g": round(glycogen, 1),
            "est_blood_glucose_mM": round(glucose_mM, 2),
            "p_ketosis": round(p_ketosis, 3),
            "phase": phase,
            "source": self.source,
        }

    def verify(self) -> bool:
        early = self.compute(4)
        late = self.compute(18)
        assert early["p_ketosis"] < late["p_ketosis"]
        assert early["phase"] == "fed_glucose"
        assert late["phase"] == "ketosis_onset"
        # Ketosis probability is monotonic in fasting duration
        ps = [self.compute(h)["p_ketosis"] for h in range(0, 24, 3)]
        assert all(b >= a for a, b in zip(ps, ps[1:]))
        return True
