"""Frontier status lattice. Nothing upgrades status silently."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Dict, List

LATTICE = ["PROVED", "LEAN_SCAFFOLD", "PROVED_CLASSICAL", "PROVED_ALGORITHM",
           "DESCRIPTIVE", "CONJECTURE", "INSTRUMENT", "RESEARCH_INSTRUMENT",
           "INSTRUMENT_VERIFIED_3AP_FREE", "IMPOSSIBLE", "FAILED", "EMPTY",
           "MACHINE_CHECKED", "GAPS_REMAIN", "LEAN_UNAVAILABLE"]

@dataclass
class FrontierReport:
    results: List[Dict[str, Any]] = field(default_factory=list)
    def add(self, name: str, status: str, **data):
        assert status in LATTICE, f"unknown status {status}"
        self.results.append({"name": name, "status": status, **data})
    def to_dict(self):
        from research.cqrf.core.guardrails import assert_epistemologically_safe
        d = {"frontier_report": self.results,
             "note": "Structural mathematics of the Parikh map. No meaning, no miracle claims."}
        assert_epistemologically_safe(d)
        return d
