"""EthicsCore — Multi-tradition ethical reasoning orchestrator.

Usage:
    core = EthicsCore()
    result = core.analyze({"subject": "riba", "description": "charging interest"})
    print(result.consensus)    # "CONTESTED" or "APPROVED" or "REJECTED"
    print(result.per_tradition)
    print(result.moral_uncertainty)
"""

from __future__ import annotations

import sys
import os
import math
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional

# Wire to project root so nomos.* imports work
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)
))))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

# ── Adapter imports (each wrapped in try/except for graceful degradation) ──

_adapters_available: Dict[str, Any] = {}

try:
    from core.nomos.traditions.islamic_adapter import IslamicTraditionAdapter
    _adapters_available["islamic"] = IslamicTraditionAdapter
except ImportError:
    pass

try:
    from core.nomos.traditions.kantian_adapter import KantianAdapter
    _adapters_available["kantian"] = KantianAdapter
except ImportError:
    pass

try:
    from core.nomos.traditions.utilitarian_adapter import UtilitarianAdapter
    _adapters_available["utilitarian"] = UtilitarianAdapter
except ImportError:
    pass

try:
    from core.nomos.traditions.virtue_ethics_adapter import VirtueEthicsAdapter
    _adapters_available["virtue_ethics"] = VirtueEthicsAdapter
except ImportError:
    pass


@dataclass
class TraditionAnalysis:
    tradition: str
    score: float        # 0.0 (strongly opposes) to 1.0 (strongly approves)
    approves: bool      # score >= 0.5
    reasoning: str      # brief label e.g. "Virtue: aligned with justice and temperance"


@dataclass
class EthicsReport:
    situation: str
    per_tradition: Dict[str, TraditionAnalysis]
    consensus: str              # "APPROVED" | "REJECTED" | "CONTESTED"
    approving_traditions: List[str]
    rejecting_traditions: List[str]
    moral_uncertainty: float    # 0.0 = full consensus, 1.0 = maximum divergence
    recommendation: str         # brief text summary
    minority_view: str          # "" if no minority, else description


# ── Reasoning labels per tradition ─────────────────────────────────────────

def _label(tradition: str, score: float, approves: bool) -> str:
    """Generate a brief human-readable reasoning label."""
    if tradition == "islamic":
        if approves:
            return "Islamic: action is halal or fulfils an obligation"
        return "Islamic: action violates Islamic law (haram or makruh)"
    elif tradition == "kantian":
        if approves:
            return "Kantian: maxim is universalizable and respects rational agency"
        return "Kantian: maxim fails Categorical Imperative (non-universalizable or treats persons as means)"
    elif tradition == "utilitarian":
        if approves:
            return f"Utilitarian: net positive welfare (score={score:.2f})"
        return f"Utilitarian: net negative welfare (score={score:.2f})"
    elif tradition == "virtue_ethics":
        if approves:
            return "Virtue: aligned with justice, temperance, and eudaimonia"
        return "Virtue: expresses vice or contrary to human flourishing"
    return f"{tradition}: score={score:.2f}"


class EthicsCore:
    """Run ethical analysis across all 4 tradition adapters."""

    APPROVAL_THRESHOLD = 0.5  # score >= 0.5 means tradition approves

    def __init__(self):
        """Initialize all available tradition adapters.

        Handles ImportError gracefully — if an adapter can't be loaded,
        it is simply omitted from analysis.
        """
        self._adapters: Dict[str, Any] = {}
        for name, cls in _adapters_available.items():
            try:
                self._adapters[name] = cls()
            except Exception:
                pass  # Skip adapters that fail to instantiate

    def analyze(self, action: Dict[str, Any], situation: str = "") -> EthicsReport:
        """Run action through all tradition adapters.

        Args:
            action: Dict with keys like 'subject', 'description', 'beneficiaries',
                    'harmed_parties', 'intensity', 'certainty', 'reversible', 'maxim'
            situation: Optional human-readable description of the situation.

        Returns:
            EthicsReport with per-tradition scores and consensus.
        """
        if not situation:
            situation = action.get("description", action.get("subject", "unspecified"))

        per_tradition: Dict[str, TraditionAnalysis] = {}

        for tradition_name, adapter in self._adapters.items():
            try:
                score = float(adapter.evaluate(action, {}))
            except Exception:
                score = 0.5  # neutral fallback

            # Clamp to [0, 1]
            score = max(0.0, min(1.0, score))
            approves = score >= self.APPROVAL_THRESHOLD
            reasoning = _label(tradition_name, score, approves)

            per_tradition[tradition_name] = TraditionAnalysis(
                tradition=tradition_name,
                score=score,
                approves=approves,
                reasoning=reasoning,
            )

        # ── Consensus logic ────────────────────────────────────────────────
        approving = [t for t, a in per_tradition.items() if a.approves]
        rejecting = [t for t, a in per_tradition.items() if not a.approves]

        if not per_tradition:
            consensus = "UNDETERMINED"
        elif len(approving) == len(per_tradition):
            consensus = "APPROVED"
        elif len(rejecting) == len(per_tradition):
            consensus = "REJECTED"
        else:
            consensus = "CONTESTED"

        # ── Moral uncertainty (std dev of scores, normalised) ──────────────
        scores = [a.score for a in per_tradition.values()]
        moral_uncertainty = _std_dev(scores) if len(scores) > 1 else 0.0

        # ── Minority view ──────────────────────────────────────────────────
        minority_view = ""
        if consensus == "APPROVED" and len(rejecting) == 1:
            minority_view = (
                f"{rejecting[0].capitalize()} tradition dissents "
                f"(score={per_tradition[rejecting[0]].score:.2f}): "
                f"{per_tradition[rejecting[0]].reasoning}"
            )
        elif consensus == "REJECTED" and len(approving) == 1:
            minority_view = (
                f"{approving[0].capitalize()} tradition dissents "
                f"(score={per_tradition[approving[0]].score:.2f}): "
                f"{per_tradition[approving[0]].reasoning}"
            )

        # ── Recommendation ─────────────────────────────────────────────────
        recommendation = _build_recommendation(
            consensus, approving, rejecting, moral_uncertainty
        )

        return EthicsReport(
            situation=situation,
            per_tradition=per_tradition,
            consensus=consensus,
            approving_traditions=approving,
            rejecting_traditions=rejecting,
            moral_uncertainty=round(moral_uncertainty, 4),
            recommendation=recommendation,
            minority_view=minority_view,
        )

    def get_traditions(self) -> List[str]:
        """Return list of available tradition names."""
        return list(self._adapters.keys())


# ── Helpers ────────────────────────────────────────────────────────────────

def _std_dev(values: List[float]) -> float:
    """Population standard deviation, normalised to [0, 1].

    Max possible std dev for [0,1] scores is 0.5 (half approve 0.0,
    half reject 1.0), so we normalise by dividing by 0.5.
    """
    if len(values) < 2:
        return 0.0
    n = len(values)
    mean = sum(values) / n
    variance = sum((v - mean) ** 2 for v in values) / n
    std = math.sqrt(variance)
    # Normalise: max std for [0,1] uniform split is 0.5
    return min(1.0, std / 0.5)


def _build_recommendation(
    consensus: str,
    approving: List[str],
    rejecting: List[str],
    moral_uncertainty: float,
) -> str:
    """Build a short recommendation string."""
    if consensus == "APPROVED":
        return (
            "All traditions approve this action. It may be undertaken with "
            "ethical confidence."
        )
    if consensus == "REJECTED":
        return (
            "All traditions reject this action. Strong cross-traditional consensus "
            "against proceeding."
        )
    # CONTESTED
    n_approve = len(approving)
    n_reject = len(rejecting)
    if moral_uncertainty > 0.5:
        certainty_label = "highly contested"
    elif moral_uncertainty > 0.25:
        certainty_label = "moderately contested"
    else:
        certainty_label = "mildly contested"

    return (
        f"Action is {certainty_label}: {n_approve} tradition(s) approve "
        f"({', '.join(approving) or 'none'}), "
        f"{n_reject} tradition(s) reject "
        f"({', '.join(rejecting) or 'none'}). "
        "Consider the values most relevant to your context."
    )
