"""NormativeEngine — Universal deontic solver.

Given jurisdiction + action + context → return deontic status.

Usage:
    engine = NormativeEngine()
    engine.add_norm("gdpr_biometric", "prohibited", "collect_biometric_data", "EU", strength=1.0)
    result = engine.query(action="collect_biometric_data", jurisdiction="EU")
    print(result.status)  # "PROHIBITED"
    print(result.explanation)
"""

from __future__ import annotations

import sys
import os
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional

# Wire to project root so nomos.* imports work
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)
))))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from core.nomos.reasoning.advanced_solvers.smt_solver import SMTDeonticSolver, DeonticStatus

# ── Deontic precedence: higher index = higher priority ─────────────────────
_DEONTIC_PRIORITY: Dict[str, int] = {
    "discouraged":  1,
    "permitted":    2,
    "recommended":  3,
    "obligatory":   4,
    "prohibited":   5,   # Prohibition always wins by default
}

_STATUS_LABELS: Dict[str, str] = {
    "obligatory":  "OBLIGATORY",
    "recommended": "RECOMMENDED",
    "permitted":   "PERMITTED",
    "discouraged": "DISCOURAGED",
    "prohibited":  "PROHIBITED",
}

_TYPE_TO_DEONTIC: Dict[str, DeonticStatus] = {
    "obligatory":  DeonticStatus.WAJIB,
    "recommended": DeonticStatus.MUSTAHABB,
    "permitted":   DeonticStatus.MUBAH,
    "discouraged": DeonticStatus.MAKRUH,
    "prohibited":  DeonticStatus.HARAM,
}

_TYPE_TO_STRENGTH: Dict[str, float] = {
    "obligatory":  1.0,
    "recommended": 0.75,
    "permitted":   0.5,
    "discouraged": 0.25,
    "prohibited":  0.0,
}


@dataclass
class NormEntry:
    norm_id: str
    action: str
    deontic_type: str       # "obligatory" | "recommended" | "permitted" | "discouraged" | "prohibited"
    jurisdiction: str
    strength: float         # 0.0-1.0
    effective_date: Optional[str] = None
    conditions: List[str] = field(default_factory=list)
    order: int = 0          # insertion order


@dataclass
class NormativeResult:
    action: str
    jurisdiction: str
    status: str             # "OBLIGATORY" | "RECOMMENDED" | "PERMITTED" | "DISCOURAGED" | "PROHIBITED" | "UNDETERMINED"
    triggered_norms: List[str]
    conditions: List[str]
    explanation: str
    confidence: float       # 0.0-1.0
    conflicts: List[Dict] = field(default_factory=list)


class NormativeEngine:
    """Query deontic status of actions across jurisdictions."""

    def __init__(self):
        self._norms: List[NormEntry] = []
        self._solver = SMTDeonticSolver()
        self._norm_counter = 0

    # ── Norm Management ────────────────────────────────────────────────────

    def add_norm(
        self,
        norm_id: str,
        deontic_type: str,
        action: str,
        jurisdiction: str = "general",
        strength: float = 1.0,
        effective_date: Optional[str] = None,
        conditions: Optional[List[str]] = None,
    ) -> None:
        """Register a norm in the engine.

        Args:
            norm_id:        Unique identifier.
            deontic_type:   "obligatory" | "recommended" | "permitted" |
                            "discouraged" | "prohibited"
            action:         The action this norm governs.
            jurisdiction:   Jurisdiction string (e.g. "EU", "US", "general").
            strength:       Deontic strength override [0.0, 1.0].
            effective_date: Optional ISO date string for temporal ordering.
            conditions:     Optional list of condition strings.
        """
        norm_type = deontic_type.lower()

        entry = NormEntry(
            norm_id=norm_id,
            action=action.lower(),
            deontic_type=norm_type,
            jurisdiction=jurisdiction,
            strength=strength,
            effective_date=effective_date,
            conditions=conditions or [],
            order=self._norm_counter,
        )
        self._norms.append(entry)
        self._norm_counter += 1

        # Register with SMT solver for conflict detection
        deontic_status = _TYPE_TO_DEONTIC.get(norm_type, DeonticStatus.MUBAH)
        self._solver.add_deontic_status(
            ruling=(norm_id, action.lower()),
            status=deontic_status,
            confidence=min(1.0, strength),
        )

    # ── Query ──────────────────────────────────────────────────────────────

    def query(
        self,
        action: str,
        jurisdiction: str = "general",
        context: Optional[Dict[str, Any]] = None,
    ) -> NormativeResult:
        """Query the deontic status of an action under a jurisdiction.

        Returns UNDETERMINED if no norms apply.
        Priority: prohibited > obligatory > recommended > permitted > discouraged

        Args:
            action:       The action to query.
            jurisdiction: Jurisdiction to filter norms.
            context:      Optional additional context dict.

        Returns:
            NormativeResult with the resolved deontic status.
        """
        action_key = action.lower()
        applicable = self._get_applicable_norms(action_key, jurisdiction)

        if not applicable:
            return NormativeResult(
                action=action,
                jurisdiction=jurisdiction,
                status="UNDETERMINED",
                triggered_norms=[],
                conditions=[],
                explanation=f"No norms found for action '{action}' under jurisdiction '{jurisdiction}'.",
                confidence=0.0,
            )

        # Resolve: prohibited takes highest priority, then obligation, etc.
        winning_norm = self._resolve_winning_norm(applicable)
        status_label = _STATUS_LABELS.get(winning_norm.deontic_type, "UNDETERMINED")

        triggered_ids = [n.norm_id for n in applicable]
        all_conditions: List[str] = []
        for n in applicable:
            all_conditions.extend(n.conditions)

        # Detect conflicts among applicable norms
        conflicts = self._detect_applicable_conflicts(applicable)

        # Confidence: decreases with more conflicts
        confidence = 1.0 - (min(len(conflicts), 3) * 0.15)
        confidence = max(0.1, confidence)

        explanation = (
            f"Action '{action}' in jurisdiction '{jurisdiction}' is {status_label} "
            f"(determined by norm '{winning_norm.norm_id}', strength={winning_norm.strength:.2f}). "
            f"{len(applicable)} norm(s) matched."
        )
        if conflicts:
            explanation += f" {len(conflicts)} conflict(s) detected."

        return NormativeResult(
            action=action,
            jurisdiction=jurisdiction,
            status=status_label,
            triggered_norms=triggered_ids,
            conditions=all_conditions,
            explanation=explanation,
            confidence=round(confidence, 4),
            conflicts=conflicts,
        )

    # ── Conflict Detection ─────────────────────────────────────────────────

    def detect_conflicts(self, jurisdiction: str = None) -> List[Dict]:
        """Detect deontic conflicts (wajib vs haram) in registered norms.

        Args:
            jurisdiction: If provided, only check norms from this jurisdiction.

        Returns:
            List of conflict dicts.
        """
        norms = self._norms
        if jurisdiction:
            norms = [n for n in norms if n.jurisdiction == jurisdiction]

        conflicts = []
        _OBLIGATORY_TYPES = {"obligatory", "recommended"}
        _PROHIBITED_TYPES = {"prohibited", "discouraged"}

        for i, a in enumerate(norms):
            for b in norms[i + 1:]:
                # Same action required
                if a.action != b.action:
                    continue
                # Same or overlapping jurisdiction
                same_jur = (
                    a.jurisdiction == b.jurisdiction
                    or a.jurisdiction == "general"
                    or b.jurisdiction == "general"
                )
                if not same_jur:
                    continue

                a_oblig = a.deontic_type in _OBLIGATORY_TYPES
                b_oblig = b.deontic_type in _OBLIGATORY_TYPES
                a_prohib = a.deontic_type in _PROHIBITED_TYPES
                b_prohib = b.deontic_type in _PROHIBITED_TYPES

                is_conflict = (a_oblig and b_prohib) or (a_prohib and b_oblig)
                if is_conflict:
                    strong = (
                        (a.deontic_type == "obligatory" and b.deontic_type == "prohibited")
                        or (b.deontic_type == "obligatory" and a.deontic_type == "prohibited")
                    )
                    conflicts.append({
                        "norm_a": a.norm_id,
                        "norm_b": b.norm_id,
                        "action": a.action,
                        "type": "wajib_haram" if strong else "soft_conflict",
                        "strength_a": a.strength,
                        "strength_b": b.strength,
                        "jurisdiction": a.jurisdiction,
                    })

        return conflicts

    # ── Conflict Resolution ────────────────────────────────────────────────

    def resolve_conflict(
        self,
        norm_a: str,
        norm_b: str,
        strategy: str = "temporal",
    ) -> str:
        """Resolve conflict between two norms. Returns winning norm_id.

        Args:
            norm_a:   First norm ID.
            norm_b:   Second norm ID.
            strategy: "temporal" | "strength" | "jurisdiction"

        Returns:
            The winning norm_id as a string.
        """
        entry_a = self._find_norm(norm_a)
        entry_b = self._find_norm(norm_b)

        if entry_a is None and entry_b is None:
            raise ValueError(f"Neither norm '{norm_a}' nor '{norm_b}' found.")
        if entry_a is None:
            return norm_b
        if entry_b is None:
            return norm_a

        if strategy == "temporal":
            # Later-registered norm wins (naskh: later abrogates earlier)
            return norm_b if entry_b.order >= entry_a.order else norm_a

        elif strategy == "strength":
            return norm_a if entry_a.strength >= entry_b.strength else norm_b

        elif strategy == "jurisdiction":
            # More specific jurisdiction overrides "general"
            if entry_a.jurisdiction == "general" and entry_b.jurisdiction != "general":
                return norm_b
            if entry_b.jurisdiction == "general" and entry_a.jurisdiction != "general":
                return norm_a
            # Both specific or both general: fall back to strength
            return norm_a if entry_a.strength >= entry_b.strength else norm_b

        else:
            raise ValueError(
                f"Unknown strategy '{strategy}'. Valid: temporal, strength, jurisdiction"
            )

    # ── Reset & Accessors ──────────────────────────────────────────────────

    def reset(self) -> None:
        """Clear all norms."""
        self._norms.clear()
        self._norm_counter = 0
        self._solver.reset()

    def get_norms(self, jurisdiction: str = None) -> List[NormEntry]:
        """Get all norms, optionally filtered by jurisdiction."""
        if jurisdiction is None:
            return list(self._norms)
        return [n for n in self._norms if n.jurisdiction == jurisdiction]

    # ── Private Helpers ────────────────────────────────────────────────────

    def _get_applicable_norms(
        self, action_key: str, jurisdiction: str
    ) -> List[NormEntry]:
        """Return norms that match the action + jurisdiction."""
        result = []
        for n in self._norms:
            if n.action != action_key:
                continue
            # Norm applies if jurisdiction matches or norm is "general"
            if (
                n.jurisdiction == jurisdiction
                or n.jurisdiction == "general"
                or jurisdiction == "general"
            ):
                result.append(n)
        return result

    def _resolve_winning_norm(self, norms: List[NormEntry]) -> NormEntry:
        """Pick the highest-priority norm from a list."""
        # Priority: prohibited(5) > obligatory(4) > recommended(3) > permitted(2) > discouraged(1)
        return max(
            norms,
            key=lambda n: (
                _DEONTIC_PRIORITY.get(n.deontic_type, 0),
                n.strength,
                n.order,  # tiebreak: later norm wins
            ),
        )

    def _detect_applicable_conflicts(self, norms: List[NormEntry]) -> List[Dict]:
        """Detect conflicts within a set of applicable norms."""
        if len(norms) < 2:
            return []
        return self.detect_conflicts()

    def _find_norm(self, norm_id: str) -> Optional[NormEntry]:
        """Find a norm by its ID."""
        for n in self._norms:
            if n.norm_id == norm_id:
                return n
        return None

    def __repr__(self) -> str:
        return f"NormativeEngine(norms={len(self._norms)})"
