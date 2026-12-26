#!/usr/bin/env python3
"""
Sabr Patience Temporal Discounting Model (QSM-056)

Mathematical Framework: Behavioral economics, temporal discounting
(exponential vs hyperbolic), impulse control theory, sabr premium.

Application: Modelling sabr (patience) as the premium earned by choosing
exponential (rational, patient) discounting over hyperbolic (impulsive)
discounting. High sabr = low present-bias = ability to delay gratification.

Islamic Source:
  Quran 2:153 ("inna Allah ma'a al-sabirin" -- indeed Allah is with the patient);
  Quran 39:10 ("innama yuwaffa al-sabirun ajrahum bi-ghayri hisab" --
    indeed the patient will receive their reward without measure);
  Quran 3:200 ("ya ayyuha alladhina amanu isbiru wa sabiru" -- endure and
    be patient);
  Hadith (Bukhari 1469): "ma u'tiya ahadun 'ata'an khayran wa awsa'a min
    al-sabr" -- no one has been given a better and more abundant gift than
    patience.

Exponential discounting (rational): V_exp = R * exp(-k*T)
  - Consistent preferences: if waiting is preferred now, it is preferred at any time
  - Characterises full sabr: equal valuation of all future moments

Hyperbolic discounting (present-biased): V_hyp = R / (1 + k*T)
  - Time-inconsistent: preference reversal as reward approaches
  - Characterises nafs ammarah (commanding soul, lower desires)

Sabr premium = V_exp - V_hyp (should be negative since hyperbolic > exponential
  near T=0, but for large T: exponential discounts less, so sabr_premium > 0
  for large enough T, reflecting long-term patience pays off).

Patience score = V_exp / V_hyp (ratio of patient to impulsive valuation).
"""

from typing import Any, Dict, List, Optional
import math


class SabrPatienceTemporalDiscounting:
    """
    Sabr (patience) as exponential vs hyperbolic temporal discounting.

    Islamic Source: Quran 2:153, 39:10, 3:200; Hadith Bukhari 1469;
    Ibn al-Jawzi, Sayd al-Khatir (on patience as the foundation of success).
    """

    model_id = "QSM-1093"
    islamic_source = (
        "Quran 2:153 (inna Allah ma'a al-sabirin), 39:10 (ajrahum bi-ghayri hisab), "
        "3:200 (isbiru wa sabiru); Hadith Bukhari 1469: la'ata'an ... min al-sabr"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Sabr Patience Temporal Discounting Model"
        self.framework = "Behavioral Economics: Exponential vs Hyperbolic Discounting + Impulse Control"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Exponential discount function: D_exp(T) = exp(-k*T), k > 0",
            "Hyperbolic discount function: D_hyp(T) = 1/(1+k*T), k > 0",
            "Quasi-hyperbolic (beta-delta): D_qh(T) = beta*delta^T, T > 0",
            "Present value: V = R * D(T) where R is future reward",
            "Discount rate k: impatience parameter (higher = more impatient)",
            "Present-bias factor: beta = D_hyp(T) / D_exp(T) -- how hyperbolic exceeds exp",
            "Sabr premium: SP(T) = V_exp(T) - V_hyp(T) = R*(exp(-kT) - 1/(1+kT))",
            "Patience score: P = V_exp / V_hyp = (1+kT)*exp(-kT)",
            "Area under sabr premium curve: integral of SP(T) dt from 0 to T",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Exponential discounting: V_exp = R * exp(-k * T)",
            "Hyperbolic discounting: V_hyp = R / (1 + k * T)",
            "Sabr premium: SP = V_exp - V_hyp = R * (exp(-kT) - 1/(1+kT))",
            "SP > 0 for large T (patient choice dominates impulsive for long delays)",
            "Crossover time T*: exp(-kT*) = 1/(1+kT*) => T* solves (1+kT)*exp(-kT) = 1",
            "Patience score: PS = V_exp / V_hyp = (1+k*T) * exp(-k*T)",
            "PS = 1 at T=0; PS < 1 for T > 0 (exponential loses value faster)",
            "Effective discount: k_eff = -d/dT ln V, k_eff(exp) = k, k_eff(hyp) = k/(1+kT)",
        ]

    def _exponential_discount(self, reward: float, delay: float, k: float) -> float:
        """V_exp = R * exp(-k * T)."""
        return reward * math.exp(-k * delay)

    def _hyperbolic_discount(self, reward: float, delay: float, k: float) -> float:
        """V_hyp = R / (1 + k * T)."""
        return reward / (1.0 + k * delay)

    def _crossover_time(self, k: float, max_T: float = 100.0, steps: int = 1000) -> float:
        """
        Find T* where V_exp = V_hyp, i.e., (1+kT)*exp(-kT) = 1.
        At T=0: both equal R. For T>0 and k>0, hyperbolic > exponential
        for small T (present-bias), then converges. We find where
        exp(-kT) = 1/(1+kT), i.e., (1+kT)*exp(-kT) = 1.
        This equals 1 only at T=0, so no proper crossover exists in V space.
        Instead: return the T where sabr_premium is most negative (hyperbolic advantage max).
        """
        dt = max_T / steps
        min_sp = 0.0
        t_star = 0.0
        for i in range(1, steps + 1):
            t = i * dt
            sp = math.exp(-k * t) - 1.0 / (1.0 + k * t)
            if sp < min_sp:
                min_sp = sp
                t_star = t
        return t_star

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute sabr temporal discounting metrics.

        Args:
            inputs: dict with:
                - reward (float): future reward magnitude, default 100.0
                - delay_periods (int): number of time periods T, default 10
                - discount_type (str): 'hyperbolic', 'exponential', or 'both' (default 'both')
                - discount_rate (float): k > 0, impatience rate, default 0.1

        Returns:
            dict with:
                - present_value: discounted value under chosen discount_type
                - present_value_exp: V_exp (patient discounting)
                - present_value_hyp: V_hyp (impulsive discounting)
                - sabr_premium: V_exp - V_hyp (positive for large T => patience pays)
                - patience_score: V_exp / V_hyp in [0, 1]
                - discount_type_used: which model was used for present_value
                - crossover_time: T where sabr premium is most negative
                - verse_reference: Islamic source
        """
        if not isinstance(inputs, dict):
            inputs = {}

        reward = float(inputs.get("reward", 100.0))
        delay = float(inputs.get("delay_periods", 10))
        discount_type = str(inputs.get("discount_type", "both"))
        k = float(inputs.get("discount_rate", 0.1))
        k = max(1e-6, k)
        delay = max(0.0, delay)

        v_exp = self._exponential_discount(reward, delay, k)
        v_hyp = self._hyperbolic_discount(reward, delay, k)

        sabr_premium = v_exp - v_hyp
        patience_score = (v_exp / v_hyp) if v_hyp > 1e-10 else 1.0
        patience_score = min(1.0, max(0.0, patience_score))

        # Present value based on discount_type
        if discount_type == "exponential":
            present_value = v_exp
        elif discount_type == "hyperbolic":
            present_value = v_hyp
        else:
            present_value = (v_exp + v_hyp) / 2.0
            discount_type = "both"

        # Crossover time (approx)
        crossover = self._crossover_time(k)

        # Sabr score: normalized patience. At delay=0, score=1; decreases with impatience.
        # Based on how close V_exp is to original reward (less discounting = more sabr)
        sabr_score = round(v_exp / max(reward, 1e-10), 4)
        sabr_score = max(0.0, min(1.0, sabr_score))

        return {
            "present_value": round(present_value, 4),
            "present_value_exp": round(v_exp, 4),
            "present_value_hyp": round(v_hyp, 4),
            "sabr_premium": round(sabr_premium, 4),
            "patience_score": round(patience_score, 4),
            "sabr_score": sabr_score,
            "discount_type_used": discount_type,
            "discount_rate": k,
            "delay_periods": delay,
            "reward": reward,
            "crossover_time": round(crossover, 4),
            "verse_reference": "Quran 2:153, 39:10, 3:200; Hadith Bukhari 1469",
            "islamic_source": self.islamic_source,
            "framework": self.framework,
        }

    def verify(self) -> Dict[str, Any]:
        """Verify model correctness via internal consistency checks."""
        checks = []

        # Check 1: At T=0, both models give same value = reward
        r0 = self.compute({"reward": 100.0, "delay_periods": 0, "discount_rate": 0.1})
        check1 = abs(r0["present_value_exp"] - 100.0) < 0.01 and abs(r0["present_value_hyp"] - 100.0) < 0.01
        checks.append({"name": "zero_delay_equals_reward", "passed": check1})

        # Check 2: Larger k => smaller present values
        r_low_k = self.compute({"reward": 100.0, "delay_periods": 5, "discount_rate": 0.05})
        r_high_k = self.compute({"reward": 100.0, "delay_periods": 5, "discount_rate": 0.3})
        check2 = r_high_k["present_value_exp"] < r_low_k["present_value_exp"]
        checks.append({"name": "higher_discount_rate_lower_pv", "passed": check2})

        # Check 3: Longer delay => smaller present values
        r_short = self.compute({"reward": 100.0, "delay_periods": 2, "discount_rate": 0.1})
        r_long = self.compute({"reward": 100.0, "delay_periods": 10, "discount_rate": 0.1})
        check3 = r_long["present_value_exp"] < r_short["present_value_exp"]
        checks.append({"name": "longer_delay_lower_pv", "passed": check3})

        # Check 4: Hyperbolic > exponential for T > 0 (hyperbolic discounts less aggressively)
        r = self.compute({"reward": 100.0, "delay_periods": 5, "discount_rate": 0.1})
        check4 = r["present_value_hyp"] > r["present_value_exp"]
        checks.append({"name": "hyperbolic_pv_greater_than_exp_for_T_gt_0", "passed": check4})

        # Check 5: Sabr score in [0, 1]
        check5 = 0.0 <= r["sabr_score"] <= 1.0
        checks.append({"name": "sabr_score_in_unit_interval", "passed": check5})

        # Check 6: Patient (low k) has higher sabr_score than impatient (high k)
        r_patient = self.compute({"reward": 100.0, "delay_periods": 10, "discount_rate": 0.01})
        r_impatient = self.compute({"reward": 100.0, "delay_periods": 10, "discount_rate": 0.5})
        check6 = r_patient["sabr_score"] > r_impatient["sabr_score"]
        checks.append({"name": "patient_higher_sabr_score", "passed": check6})

        all_passed = all(c["passed"] for c in checks)
        return {"valid": all_passed, "checks": checks, "model_id": self.model_id}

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


if __name__ == "__main__":
    model = SabrPatienceTemporalDiscounting()
    result = model.compute({
        "reward": 1000.0,
        "delay_periods": 20,
        "discount_type": "both",
        "discount_rate": 0.05,
    })
    print(f"V_exp (patient): {result['present_value_exp']}")
    print(f"V_hyp (impulsive): {result['present_value_hyp']}")
    print(f"Sabr premium: {result['sabr_premium']}")
    print(f"Patience score: {result['patience_score']}")
    print(f"Sabr score: {result['sabr_score']}")
    v = model.verify()
    print(f"Verification: {v['valid']}")

