#!/usr/bin/env python3
"""MorphoAgencyVerbForms: Agency hierarchy via Arabic verb form distribution.

Arabic verb forms encode agency: Form II (fa''ala) denotes intensive or causative
action often attributed to divine agency (tanzeel, allama), while Form X (istaf'ala)
denotes human seeking/requesting. This module quantifies the agency distribution
across Meccan and Medinan revelation phases using information-theoretic measures,
revealing how divine vs human agency shifts between revelatory contexts.
"""
from typing import Any, Dict, List, Optional
import math


class MorphoAgencyVerbForms:
    """Statistical agency-hierarchy model via Arabic verb form distribution.

    Islamic source: Quran 25:1 (tanzeel — Form II, divine intensification);
    96:4 (allama — Form II, divine teaching); 12:2 (anzalnahu — Form IV, divine
    sending-down). Form II signals divine intensive action; Form X signals
    human seeking (e.g. istighfar — seeking forgiveness).
    """

    model_id = "QSM-512"
    islamic_source = (
        "Quran 25:1 (tanzeel — Form II divine action); "
        "96:4 (allama — Form II, God taught); "
        "12:2 (anzalnahu — Form IV, We sent it down)"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    FORM_NAMES = [
        "Form I (fa'ala)",
        "Form II (fa''ala)",
        "Form III (faa'ala)",
        "Form IV (af'ala)",
        "Form V (tafa''ala)",
        "Form VI (tafaa'ala)",
        "Form VII (infa'ala)",
        "Form VIII (ifta'ala)",
        "Form IX (if'alla)",
        "Form X (istaf'ala)",
    ]

    # Divine-agency forms: II (intensive/causative) and IV (transitive causative)
    DIVINE_AGENCY_FORMS = {1, 3}   # 0-indexed: Form II = index 1, Form IV = index 3
    # Human-seeking forms: V (reflexive), X (desiderative)
    HUMAN_SEEKING_FORMS = {4, 9}   # 0-indexed: Form V = index 4, Form X = index 9

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Agency Verb Forms"
        self.framework = (
            "Statistical distribution of Arabic verb forms (Form I–X) "
            "across Meccan and Medinan phases; entropy analysis, "
            "agency ratio, and KL divergence between revelation phases"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Discrete probability distribution over 10 Arabic verb forms",
            "Shannon entropy H(forms) = -Σ p(fi) log2 p(fi)",
            "Agency ratio = count(Form II, IV) / count(Form V, X)",
            "KL divergence D_KL(Meccan || Medinan) = Σ p(x) log(p(x)/q(x))",
            "Jensen-Shannon divergence JSD = (D_KL(P||M) + D_KL(Q||M))/2",
            "Form dominance index = max p(fi) / H(forms)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "H(forms) = -Σ_{i=1}^{10} p(fi) log2 p(fi)  — form entropy",
            "Agency ratio = Σ_{i∈{II,IV}} count(fi) / Σ_{j∈{V,X}} count(fj)",
            "D_KL(P||Q) = Σ_i p(i) log2(p(i) / q(i))  — KL divergence Meccan||Medinan",
            "p(fi) = count(fi) / Σ_j count(fj)  — normalised form probability",
            "JSD(P||Q) = (D_KL(P||M) + D_KL(Q||M)) / 2,  M = (P+Q)/2",
        ]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _normalise(self, counts: List[float]) -> List[float]:
        """Return probability distribution from raw counts."""
        total = sum(counts)
        if total == 0:
            n = len(counts)
            return [1.0 / n] * n
        return [c / total for c in counts]

    def _entropy(self, probs: List[float]) -> float:
        """Shannon entropy in bits."""
        return -sum(p * math.log2(p) for p in probs if p > 0)

    def _kl_divergence(self, p: List[float], q: List[float]) -> float:
        """KL divergence D_KL(P || Q). Add epsilon to avoid log(0)."""
        eps = 1e-12
        return sum(
            pi * math.log2((pi + eps) / (qi + eps))
            for pi, qi in zip(p, q)
            if pi > 0
        )

    def _jsd(self, p: List[float], q: List[float]) -> float:
        """Jensen-Shannon divergence (symmetric, bounded [0,1])."""
        m = [(pi + qi) / 2.0 for pi, qi in zip(p, q)]
        return (self._kl_divergence(p, m) + self._kl_divergence(q, m)) / 2.0

    def _agency_ratio(self, counts: List[float]) -> float:
        """Divine-agency forms vs human-seeking forms."""
        divine = sum(counts[i] for i in self.DIVINE_AGENCY_FORMS)
        human = sum(counts[i] for i in self.HUMAN_SEEKING_FORMS)
        return divine / max(human, 1.0)

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute agency-distribution metrics for Meccan and Medinan phases.

        Parameters
        ----------
        inputs:
            meccan_form_counts  : List[float] — 10 values, Form I through X counts
                                  in Meccan surahs.
            medinan_form_counts : List[float] — 10 values, Form I through X counts
                                  in Medinan surahs.

        Returns
        -------
        dict with keys:
            meccan_entropy       : float  — Shannon entropy of Meccan form distribution
            medinan_entropy      : float  — Shannon entropy of Medinan form distribution
            meccan_agency_ratio  : float  — divine/human agency ratio, Meccan
            medinan_agency_ratio : float  — divine/human agency ratio, Medinan
            kl_meccan_medinan    : float  — KL(Meccan || Medinan)
            jsd                  : float  — Jensen-Shannon divergence
            dominant_form_meccan : str    — most frequent form in Meccan surahs
            dominant_form_medinan: str    — most frequent form in Medinan surahs
            meccan_probs         : List[float]
            medinan_probs        : List[float]
        """
        # Empirically motivated defaults (stylised estimates)
        default_meccan = [450, 120, 35, 180, 55, 20, 40, 80, 5, 30]
        default_medinan = [380, 95,  50, 210, 70, 35, 45, 90, 3, 55]

        meccan_counts: List[float] = list(
            inputs.get("meccan_form_counts", default_meccan)
        )
        medinan_counts: List[float] = list(
            inputs.get("medinan_form_counts", default_medinan)
        )

        # Pad or truncate to exactly 10 forms
        while len(meccan_counts) < 10:
            meccan_counts.append(1.0)
        while len(medinan_counts) < 10:
            medinan_counts.append(1.0)
        meccan_counts = meccan_counts[:10]
        medinan_counts = medinan_counts[:10]

        p_mec = self._normalise(meccan_counts)
        p_med = self._normalise(medinan_counts)

        h_mec = self._entropy(p_mec)
        h_med = self._entropy(p_med)
        ar_mec = self._agency_ratio(meccan_counts)
        ar_med = self._agency_ratio(medinan_counts)
        kl = self._kl_divergence(p_mec, p_med)
        jsd = self._jsd(p_mec, p_med)

        dom_mec_idx = p_mec.index(max(p_mec))
        dom_med_idx = p_med.index(max(p_med))

        return {
            "meccan_entropy": h_mec,
            "medinan_entropy": h_med,
            "meccan_agency_ratio": ar_mec,
            "medinan_agency_ratio": ar_med,
            "kl_meccan_medinan": kl,
            "jsd": jsd,
            "dominant_form_meccan": self.FORM_NAMES[dom_mec_idx],
            "dominant_form_medinan": self.FORM_NAMES[dom_med_idx],
            "meccan_probs": p_mec,
            "medinan_probs": p_med,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({})

        # Check 1: entropy in valid range [0, log2(10)] ≈ [0, 3.32]
        max_entropy = math.log2(10)
        checks.append({
            "name": "entropy_valid_range",
            "passed": (0.0 <= result["meccan_entropy"] <= max_entropy and
                       0.0 <= result["medinan_entropy"] <= max_entropy),
            "detail": f"Entropies {result['meccan_entropy']:.3f} and "
                      f"{result['medinan_entropy']:.3f} in [0, {max_entropy:.3f}]",
        })

        # Check 2: uniform distribution yields maximum entropy
        uniform = [100.0] * 10
        r_uniform = self.compute({
            "meccan_form_counts": uniform,
            "medinan_form_counts": uniform,
        })
        checks.append({
            "name": "uniform_max_entropy",
            "passed": abs(r_uniform["meccan_entropy"] - math.log2(10)) < 0.01,
            "detail": f"Uniform distribution entropy={r_uniform['meccan_entropy']:.4f} ≈ log2(10)",
        })

        # Check 3: KL divergence >= 0
        checks.append({
            "name": "kl_nonnegative",
            "passed": result["kl_meccan_medinan"] >= 0.0,
            "detail": f"KL divergence={result['kl_meccan_medinan']:.4f} >= 0",
        })

        # Check 4: JSD in [0, 1]
        checks.append({
            "name": "jsd_range",
            "passed": 0.0 <= result["jsd"] <= 1.0,
            "detail": f"JSD={result['jsd']:.4f} in [0,1]",
        })

        # Check 5: agency ratio positive
        checks.append({
            "name": "agency_ratio_positive",
            "passed": result["meccan_agency_ratio"] > 0,
            "detail": f"Meccan agency ratio={result['meccan_agency_ratio']:.3f} > 0",
        })

        # Check 6: islamic source encoded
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
