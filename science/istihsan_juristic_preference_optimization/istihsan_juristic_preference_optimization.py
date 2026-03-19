#!/usr/bin/env python3
"""Istihsan Juristic Preference Optimization (QSM-126)
Islamic Source: Hanafi and Maliki usul al-fiqh; departing from strict analogy for stronger proof or public benefit
Math Framework: Multi-criteria decision analysis, Pareto dominance, welfare maximization
"""
from typing import Any, Dict, List, Optional
import math


class IstihsanJuristicPreferenceOptimization:
    """Istihsan (juristic preference) as multi-criteria optimization overriding strict qiyas.

    In Islamic jurisprudence, istihsan is the juristic method of departing from a
    strict analogical ruling (qiyas) when a stronger evidence, public necessity (darura),
    custom ('urf), or maslaha (public interest) justifies a different ruling.

    This corresponds mathematically to multi-criteria optimization: when qiyas (the
    baseline) is Pareto-dominated by an alternative ruling across the maqasid al-shari'ah
    (objectives of Islamic law), the jurist should prefer the alternative — this IS istihsan.

    Maqasid al-Shari'ah (objectives of Islamic law — al-Ghazali / al-Shatibi):
    1. Hifz al-din (preservation of religion)
    2. Hifz al-nafs (preservation of life)
    3. Hifz al-nasl (preservation of lineage/family)
    4. Hifz al-'aql (preservation of intellect)
    5. Hifz al-mal (preservation of wealth)
    """

    model_id = "QSM-126"
    islamic_source = (
        "Hanafi usul al-fiqh: istihsan as 'abandoning qiyas for something stronger' (al-Sarakhsi, al-Mabsut); "
        "Maliki usul: maslaha mursalah as basis for preference; "
        "Al-Shatibi: Al-Muwafaqat (maqasid al-shari'ah as optimization criteria); "
        "Quran 39:18 (alladhina yastami'una al-qawla fa-yattabi'una ahsanahu — those who listen and follow the best)"
    )
    SCHOLARLY_TIER = "TIER_3_APPLIED"

    # Default maqasid dimension names
    MAQASID_DIMENSIONS = [
        "hifz_al_din",    # preservation of religion
        "hifz_al_nafs",   # preservation of life
        "hifz_al_nasl",   # preservation of lineage
        "hifz_al_aql",    # preservation of intellect
        "hifz_al_mal",    # preservation of wealth
    ]

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Istihsan Juristic Preference Optimization"
        self.framework = "Multi-Criteria Decision Analysis / Pareto Dominance / Welfare Maximization"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Multi-criteria objective: max Σ_k w_k · f_k(ruling) subject to maqasid constraints",
            "Pareto dominance: A ≻ B iff ∀k: f_k(A) ≥ f_k(B) ∧ ∃k: f_k(A) > f_k(B)",
            "Weighted welfare: W(r) = Σ_k w_k · score_k(r) for maqasid weights w_k",
            "Istihsan justification: W(alternative) - W(qiyas) = welfare gain > 0",
            "Pareto frontier: set of rulings not dominated by any other",
            "Deviation justification: Δmaslaha = W(preferred) - W(baseline)",
            "Normalized score: score_k ∈ [0, 1] for each maqasid dimension k",
            "Istihsan score: IS = W(preferred) / max(W(all_rulings))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Weighted welfare: W(r) = Σ_k w_k · score_k(r), Σ w_k = 1",
            "Pareto check: A dom B ⟺ all(f_k(A) ≥ f_k(B)) and any(f_k(A) > f_k(B))",
            "Welfare gain: ΔW = W(preferred) - W(qiyas_baseline)",
            "Istihsan score: IS = W(preferred) / W_max where W_max = max over all rulings",
            "Deviation justified: justified = (ΔW > 0) ∧ (not pareto_dominated_by_qiyas)",
            "Composite: C(r) = geometric_mean(score_k) = (∏ score_k)^{1/n}",
            "Robustness: R = min_k(score_k) (ensures no dimension collapsed)",
            "Final ranking: rank by W(r) descending",
        ]

    def _normalize_weights(self, weights: List[float]) -> List[float]:
        """Normalize weights to sum to 1."""
        total = sum(weights)
        if total <= 0:
            n = len(weights)
            return [1.0 / n] * n if n > 0 else []
        return [w / total for w in weights]

    def _weighted_welfare(self, criteria_scores: List[float], weights: List[float]) -> float:
        """Compute weighted welfare score for a ruling."""
        # Pad or truncate scores/weights to same length
        n = min(len(criteria_scores), len(weights))
        if n == 0:
            return 0.0
        return sum(criteria_scores[i] * weights[i] for i in range(n))

    def _pareto_dominates(self, scores_a: List[float], scores_b: List[float]) -> bool:
        """Return True if A Pareto-dominates B."""
        n = min(len(scores_a), len(scores_b))
        if n == 0:
            return False
        all_geq = all(scores_a[i] >= scores_b[i] for i in range(n))
        any_gt = any(scores_a[i] > scores_b[i] for i in range(n))
        return all_geq and any_gt

    def _geometric_mean(self, scores: List[float]) -> float:
        """Compute geometric mean of scores (robustness measure)."""
        n = len(scores)
        if n == 0:
            return 0.0
        clamped = [max(1e-6, s) for s in scores]
        log_sum = sum(math.log(s) for s in clamped)
        return math.exp(log_sum / n)

    def compute(self, inputs: Dict) -> Dict:
        """Perform istihsan optimization to select preferred ruling over qiyas.

        Args:
            inputs: {
                'qiyas_ruling': {'ruling': str, 'criteria_scores': list of floats},
                'alternative_rulings': list of {'ruling': str, 'criteria_scores': list},
                'maslaha_weights': list of floats (maqasid dimension weights)
            }

        Returns:
            preferred_ruling, istihsan_score, welfare_gain, deviation_justification
        """
        qiyas = inputs.get("qiyas_ruling", {"ruling": "default_qiyas", "criteria_scores": [0.5] * 5})
        alternatives = inputs.get("alternative_rulings", [])
        raw_weights = inputs.get("maslaha_weights", [1.0, 1.0, 1.0, 1.0, 1.0])

        weights = self._normalize_weights(raw_weights)

        # Evaluate qiyas
        qiyas_scores = qiyas.get("criteria_scores", [0.5] * len(weights))
        qiyas_welfare = self._weighted_welfare(qiyas_scores, weights)
        qiyas_geo = self._geometric_mean(qiyas_scores)

        # Evaluate all rulings (qiyas + alternatives)
        all_rulings = [qiyas] + list(alternatives)
        ruling_evaluations = []

        for ruling in all_rulings:
            r_scores = ruling.get("criteria_scores", [0.5] * len(weights))
            r_welfare = self._weighted_welfare(r_scores, weights)
            r_geo = self._geometric_mean(r_scores)
            r_min = min(r_scores) if r_scores else 0.0

            ruling_evaluations.append({
                "ruling": ruling.get("ruling", "unnamed"),
                "criteria_scores": r_scores,
                "welfare": r_welfare,
                "geometric_mean": r_geo,
                "min_score": r_min,
                "is_qiyas_baseline": ruling is qiyas,
            })

        # Find maximum welfare ruling
        best_idx = max(range(len(ruling_evaluations)), key=lambda i: ruling_evaluations[i]["welfare"])
        best_ruling = ruling_evaluations[best_idx]

        # Check if best ruling Pareto-dominates qiyas
        best_scores = best_ruling["criteria_scores"]
        pareto_dominates_qiyas = self._pareto_dominates(best_scores, qiyas_scores)

        # Welfare gain over qiyas
        welfare_gain = best_ruling["welfare"] - qiyas_welfare

        # Istihsan score: normalized relative to maximum possible welfare
        max_welfare = max(r["welfare"] for r in ruling_evaluations)
        istihsan_score = best_ruling["welfare"] / max(1e-6, max_welfare)

        # Deviation justified? — is the preferred ruling different from qiyas and better?
        is_deviation = best_ruling["ruling"] != qiyas.get("ruling", "")
        justified = is_deviation and welfare_gain > 0

        if pareto_dominates_qiyas:
            justification_type = "Pareto dominance (alternative strictly better in all dimensions)"
        elif welfare_gain > 0.2:
            justification_type = "Significant maslaha gain (welfare improvement > 20%)"
        elif welfare_gain > 0:
            justification_type = "Marginal maslaha gain (minor welfare improvement)"
        else:
            justification_type = "Qiyas stands — no superior alternative found"

        # Islamic grade
        if istihsan_score >= 0.9:
            scholarly_opinion = "istihsan al-darura (necessity-based preference — strongest)"
        elif istihsan_score >= 0.75:
            scholarly_opinion = "istihsan al-sunnah (preference supported by Sunnah)"
        elif istihsan_score >= 0.6:
            scholarly_opinion = "istihsan al-ijma' (preference supported by consensus)"
        elif istihsan_score >= 0.4:
            scholarly_opinion = "istihsan al-'urf (preference based on custom)"
        else:
            scholarly_opinion = "qiyas al-jaliy (clear analogy stands — no istihsan needed)"

        return {
            "preferred_ruling": best_ruling["ruling"],
            "istihsan_score": round(istihsan_score, 4),
            "welfare_gain": round(welfare_gain, 4),
            "deviation_justification": justification_type,
            "justified": justified,
            "pareto_dominates_qiyas": pareto_dominates_qiyas,
            "qiyas_welfare": round(qiyas_welfare, 4),
            "preferred_welfare": round(best_ruling["welfare"], 4),
            "ruling_evaluations": [
                {k: round(v, 4) if isinstance(v, float) else v
                 for k, v in r.items() if k != "criteria_scores"}
                | {"criteria_scores": r["criteria_scores"]}
                for r in ruling_evaluations
            ],
            "weights_used": [round(w, 4) for w in weights],
            "scholarly_opinion": scholarly_opinion,
        }

    def verify(self) -> Dict:
        """Verify istihsan optimization model."""
        checks = []

        # Check 1: model_id
        checks.append({
            "check": "model_id_format",
            "passed": self.model_id == "QSM-126",
            "detail": f"model_id={self.model_id}",
        })

        # Check 2: Islamic source
        checks.append({
            "check": "islamic_source_present",
            "passed": "istihsan" in self.islamic_source.lower() and "maqasid" in self.islamic_source.lower(),
            "detail": "Istihsan and maqasid sources referenced",
        })

        # Check 3: Better alternative preferred over qiyas
        result = self.compute({
            "qiyas_ruling": {"ruling": "qiyas_ruling", "criteria_scores": [0.5, 0.5, 0.5, 0.5, 0.5]},
            "alternative_rulings": [
                {"ruling": "istihsan_ruling", "criteria_scores": [0.9, 0.8, 0.8, 0.9, 0.8]},
            ],
            "maslaha_weights": [0.3, 0.3, 0.2, 0.1, 0.1],
        })
        checks.append({
            "check": "better_alternative_preferred",
            "passed": result["preferred_ruling"] == "istihsan_ruling",
            "detail": f"Preferred: {result['preferred_ruling']}",
        })

        # Check 4: welfare gain > 0 when alternative is better
        checks.append({
            "check": "positive_welfare_gain",
            "passed": result["welfare_gain"] > 0,
            "detail": f"Welfare gain={result['welfare_gain']}",
        })

        # Check 5: Equal alternatives yield qiyas preference (no deviation needed)
        equal_result = self.compute({
            "qiyas_ruling": {"ruling": "qiyas", "criteria_scores": [0.7, 0.7, 0.7, 0.7, 0.7]},
            "alternative_rulings": [
                {"ruling": "alt", "criteria_scores": [0.7, 0.7, 0.7, 0.7, 0.7]},
            ],
            "maslaha_weights": [0.2, 0.2, 0.2, 0.2, 0.2],
        })
        checks.append({
            "check": "equal_alternatives_no_welfare_gain",
            "passed": abs(equal_result["welfare_gain"]) < 1e-6,
            "detail": f"Equal rulings welfare_gain={equal_result['welfare_gain']}",
        })

        # Check 6: Required output keys
        required = {"preferred_ruling", "istihsan_score", "welfare_gain", "deviation_justification"}
        checks.append({
            "check": "required_output_keys",
            "passed": required.issubset(result.keys()),
            "detail": f"Keys: {list(result.keys())}",
        })

        # Check 7: Pareto dominance detection
        checks.append({
            "check": "pareto_dominance_detected",
            "passed": result["pareto_dominates_qiyas"],
            "detail": f"Alternative Pareto-dominates qiyas: {result['pareto_dominates_qiyas']}",
        })

        all_passed = all(c["passed"] for c in checks)
        return {
            "valid": all_passed,
            "checks": checks,
            "model_id": self.model_id,
            "framework": self.framework,
        }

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
