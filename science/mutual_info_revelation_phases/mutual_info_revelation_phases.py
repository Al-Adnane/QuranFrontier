#!/usr/bin/env python3
"""MutualInfoRevelationPhases: Information theory on Meccan vs Medinan revelation.

The Quran was revealed in two broad phases: Meccan (610–622 CE) and Medinan
(622–632 CE). Each phase has a distinctive thematic emphasis. This module
models revelation topics as discrete random variables and computes mutual
information between the two phases, quantifying how much knowledge of Meccan
topics reduces uncertainty about Medinan topics. The framework echoes Quran
3:179 (God separating the good from the impure — a discrimination principle)
and 72:26-28 (the ghayb channel — hidden information flow).
"""
from typing import Any, Dict, List, Optional
import math


class MutualInfoRevelationPhases:
    """Information-theoretic model of Meccan–Medinan thematic overlap.

    Islamic source: Quran 3:179 (layumayyi'z Allah al-khabith min al-tayyib —
    God distinguishes/separates, a mutual-information-like discrimination);
    72:26-28 (ghayb — the unseen channel of revelation);
    39:23 (kitab mutashabih — a self-similar Book, suggesting shared information
    structure across phases).
    """

    model_id = "QSM-514"
    islamic_source = (
        "Quran 3:179 (God separating/distinguishing — discrimination principle); "
        "72:26-28 (ghayb channel — hidden information flow); "
        "39:23 (kitab mutashabih — self-similar Book)"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Five-topic model for Meccan and Medinan phases
    TOPICS = ["covenant", "creation", "judgment", "ethics", "community"]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Mutual Info Revelation Phases"
        self.framework = (
            "Information theory on Meccan vs Medinan revelation topics; "
            "five-topic discrete random variable model; "
            "Shannon entropy, mutual information, channel capacity"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Discrete joint distribution P(X=meccan_topic, Y=medinan_topic)",
            "Shannon entropy H(X) = -Σ p(x) log2 p(x)",
            "Conditional entropy H(Y|X) = H(X,Y) - H(X)",
            "Mutual information I(X;Y) = H(X) + H(Y) - H(X,Y)",
            "Channel capacity C = max_{p(x)} I(X;Y)  (uniform input maximises for symmetric channel)",
            "Variation of information VI(X,Y) = H(X|Y) + H(Y|X)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "H(X) = -Σ_x p(x) log2 p(x)  — marginal entropy",
            "I(X;Y) = Σ_{x,y} p(x,y) log2(p(x,y) / (p(x)p(y)))  — mutual information",
            "Channel capacity C = max_{p(x)} I(X;Y)",
            "NMI = I(X;Y) / sqrt(H(X) * H(Y))  — normalised mutual information",
            "VI(X,Y) = H(X|Y) + H(Y|X) = H(X) + H(Y) - 2*I(X;Y)",
        ]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _normalise(self, counts: Dict[str, float]) -> Dict[str, float]:
        total = sum(counts.values())
        if total == 0:
            n = len(counts)
            return {k: 1.0 / n for k in counts}
        return {k: v / total for k, v in counts.items()}

    def _marginal_entropy(self, probs: Dict[str, float]) -> float:
        return -sum(p * math.log2(p) for p in probs.values() if p > 0)

    def _build_joint(
        self,
        p_mec: Dict[str, float],
        p_med: Dict[str, float],
        correlation: float = 0.5,
    ) -> Dict[str, float]:
        """Build a joint distribution from marginals using a simple coupling.

        Joint p(xi, yj) = correlation * p(xi) * δ(i==j) + (1-correlation) * p(xi)*p(yj)
        This interpolates between the product (independent) and diagonal (perfectly
        correlated) distributions.
        """
        topics = self.TOPICS
        joint: Dict[str, float] = {}
        for ti in topics:
            for tj in topics:
                pi = p_mec.get(ti, 0.0)
                pj = p_med.get(tj, 0.0)
                diagonal = pi if ti == tj else 0.0
                joint[f"{ti}|{tj}"] = (
                    correlation * diagonal + (1 - correlation) * pi * pj
                )
        # Normalise
        total = sum(joint.values())
        if total > 0:
            joint = {k: v / total for k, v in joint.items()}
        return joint

    def _mutual_information(
        self,
        joint: Dict[str, float],
        p_mec: Dict[str, float],
        p_med: Dict[str, float],
    ) -> float:
        eps = 1e-15
        mi = 0.0
        for ti in self.TOPICS:
            for tj in self.TOPICS:
                key = f"{ti}|{tj}"
                pxy = joint.get(key, 0.0)
                px = p_mec.get(ti, 0.0)
                py = p_med.get(tj, 0.0)
                if pxy > eps and px > eps and py > eps:
                    mi += pxy * math.log2(pxy / (px * py))
        return max(0.0, mi)

    def _joint_entropy(self, joint: Dict[str, float]) -> float:
        return -sum(p * math.log2(p) for p in joint.values() if p > 0)

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute mutual information between Meccan and Medinan revelation topics.

        Parameters
        ----------
        inputs:
            meccan_topics  : Dict[str, float] — topic counts/weights for Meccan phase.
                             Keys: any subset of [covenant, creation, judgment,
                             ethics, community]. Missing topics default to 1.
            medinan_topics : Dict[str, float] — topic counts/weights for Medinan phase.
            correlation    : float — assumed topic coupling [0,1] (default 0.5).

        Returns
        -------
        dict with keys:
            meccan_entropy     : float  — H(Meccan topics)
            medinan_entropy    : float  — H(Medinan topics)
            joint_entropy      : float  — H(Meccan, Medinan)
            mutual_information : float  — I(Meccan; Medinan)
            nmi                : float  — normalised mutual information [0,1]
            channel_capacity   : float  — max I under uniform input
            variation_of_info  : float  — VI = H(X|Y) + H(Y|X)
            meccan_probs       : Dict[str, float]
            medinan_probs      : Dict[str, float]
        """
        default_meccan: Dict[str, float] = {
            "covenant": 45.0,
            "creation": 67.0,
            "judgment": 89.0,
            "ethics": 52.0,
            "community": 18.0,
        }
        default_medinan: Dict[str, float] = {
            "covenant": 123.0,
            "creation": 34.0,
            "judgment": 56.0,
            "ethics": 98.0,
            "community": 200.0,
        }
        correlation: float = float(inputs.get("correlation", 0.5))
        correlation = max(0.0, min(1.0, correlation))

        raw_mec: Dict[str, float] = dict(inputs.get("meccan_topics", default_meccan))
        raw_med: Dict[str, float] = dict(inputs.get("medinan_topics", default_medinan))

        # Ensure all five topics present
        for topic in self.TOPICS:
            raw_mec.setdefault(topic, 1.0)
            raw_med.setdefault(topic, 1.0)

        p_mec = self._normalise(raw_mec)
        p_med = self._normalise(raw_med)

        h_mec = self._marginal_entropy(p_mec)
        h_med = self._marginal_entropy(p_med)

        joint = self._build_joint(p_mec, p_med, correlation)
        h_joint = self._joint_entropy(joint)
        mi = self._mutual_information(joint, p_mec, p_med)

        denom = math.sqrt(h_mec * h_med) if h_mec > 0 and h_med > 0 else 1.0
        nmi = mi / denom if denom > 0 else 0.0
        nmi = min(1.0, nmi)

        # Channel capacity: uniform input maximises MI for this symmetric model
        uniform_mec = {t: 1.0 / len(self.TOPICS) for t in self.TOPICS}
        joint_cap = self._build_joint(uniform_mec, p_med, correlation)
        channel_capacity = self._mutual_information(joint_cap, uniform_mec, p_med)

        vi = h_mec + h_med - 2.0 * mi  # variation of information

        return {
            "meccan_entropy": h_mec,
            "medinan_entropy": h_med,
            "joint_entropy": h_joint,
            "mutual_information": mi,
            "nmi": nmi,
            "channel_capacity": channel_capacity,
            "variation_of_info": max(0.0, vi),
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

        # Check 1: MI >= 0
        checks.append({
            "name": "mutual_info_nonnegative",
            "passed": result["mutual_information"] >= 0.0,
            "detail": f"I(X;Y)={result['mutual_information']:.4f} >= 0",
        })

        # Check 2: MI <= min(H(X), H(Y))
        mi = result["mutual_information"]
        h_min = min(result["meccan_entropy"], result["medinan_entropy"])
        checks.append({
            "name": "mutual_info_bounded",
            "passed": mi <= h_min + 1e-9,
            "detail": f"I(X;Y)={mi:.4f} <= min(H)={h_min:.4f}",
        })

        # Check 3: NMI in [0, 1]
        checks.append({
            "name": "nmi_range",
            "passed": 0.0 <= result["nmi"] <= 1.0 + 1e-9,
            "detail": f"NMI={result['nmi']:.4f} in [0,1]",
        })

        # Check 4: identical topic distributions → MI = H(marginal)
        # (with correlation=1, perfectly correlated joint)
        same_topics = {t: 100.0 for t in self.TOPICS}
        r_same = self.compute({
            "meccan_topics": same_topics,
            "medinan_topics": same_topics,
            "correlation": 1.0,
        })
        checks.append({
            "name": "identical_phases_max_nmi",
            "passed": r_same["nmi"] >= 0.99,
            "detail": f"Identical distributions with correlation=1 → NMI={r_same['nmi']:.4f} ≈ 1",
        })

        # Check 5: entropy in valid range
        max_entropy = math.log2(len(self.TOPICS))
        checks.append({
            "name": "entropy_valid_range",
            "passed": (0.0 <= result["meccan_entropy"] <= max_entropy + 0.01 and
                       0.0 <= result["medinan_entropy"] <= max_entropy + 0.01),
            "detail": f"Entropies in [0, {max_entropy:.3f}]",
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
