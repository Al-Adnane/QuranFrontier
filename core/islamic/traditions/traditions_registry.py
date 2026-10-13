"""Central Registry of All Implemented Traditions.

Provides unified access to all tradition modules with graceful error handling.
Each tradition module must implement:
  - get_principles(domain: str) -> List[Dict]
  - compare_with_islamic(principle: str) -> Dict
  - get_all_domains() -> List[str]

Usage:
    from core.islamic.traditions.traditions_registry import TraditionsRegistry

    registry = TraditionsRegistry()
    print(registry.list_traditions())      # ['buddhist', 'christian', 'confucian', ...]

    jewish = registry.get("jewish")
    principles = jewish.get_principles("ethics")

    # Cross-tradition domain comparison
    all_ethics = registry.get_principles_for_domain("ethics")

    # Multi-tradition comparison of a concept
    comparisons = registry.compare_all("usury_prohibition")
"""

from __future__ import annotations

import sys
import os
from typing import Dict, List, Any, Optional

# Ensure project root on path
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)


class TraditionsRegistry:
    """Central registry of all implemented tradition principle modules."""

    def __init__(self):
        self._traditions: Dict[str, Any] = {}
        self._load_errors: Dict[str, str] = {}
        self._load_all()

    def _load_all(self) -> None:
        """Load all tradition modules with graceful error handling."""
        _loaders = {
            # Abrahamic
            "jewish": ("traditions.abrahamic.jewish_principles", "JewishPrinciples"),
            "christian": ("traditions.abrahamic.christian_principles", "ChristianPrinciples"),
            # Eastern
            "hindu": ("traditions.eastern.hindu_principles", "HinduPrinciples"),
            "buddhist": ("traditions.eastern.buddhist_principles", "BuddhistPrinciples"),
            "confucian": ("traditions.eastern.confucian_principles", "ConfucianPrinciples"),
            "taoist": ("traditions.eastern.taoist_principles", "TaoistPrinciples"),
            # Philosophical
            "stoic": ("traditions.philosophical.stoic_principles", "StoicPrinciples"),
            "zoroastrian": ("traditions.philosophical.zoroastrian_principles", "ZoroastrianPrinciples"),
        }

        for tradition_name, (module_path, class_name) in _loaders.items():
            try:
                import importlib
                mod = importlib.import_module(module_path)
                cls = getattr(mod, class_name)
                self._traditions[tradition_name] = cls()
            except Exception as e:
                self._load_errors[tradition_name] = str(e)

    def get(self, tradition_name: str) -> Optional[Any]:
        """Get a tradition module by name.

        Args:
            tradition_name: One of: jewish, christian, hindu, buddhist,
                            confucian, taoist, stoic, zoroastrian

        Returns:
            Tradition module instance, or None if not loaded
        """
        return self._traditions.get(tradition_name)

    def list_traditions(self) -> List[str]:
        """Return list of successfully loaded tradition names."""
        return sorted(self._traditions.keys())

    def list_failed(self) -> Dict[str, str]:
        """Return dict of traditions that failed to load, with error messages."""
        return dict(self._load_errors)

    def get_principles_for_domain(self, domain: str) -> Dict[str, List[Dict]]:
        """Get principles from all traditions for a specific domain.

        Args:
            domain: One of: ethics, justice, medicine, ecology, knowledge,
                    science, social, etc.

        Returns:
            Dict mapping tradition name to list of principle dicts
        """
        result = {}
        for name, tradition in self._traditions.items():
            try:
                result[name] = tradition.get_principles(domain)
            except Exception as e:
                result[name] = [{"error": str(e)}]
        return result

    def compare_all(self, principle: str) -> Dict[str, Dict]:
        """Compare a named principle across all loaded traditions vs. Islam.

        Args:
            principle: Name of the principle to compare (e.g., "usury_prohibition",
                       "stewardship", "justice", "knowledge")

        Returns:
            Dict mapping tradition name to comparison dict with keys:
            parallel, divergent, unique_islamic, unique_tradition, convergence
        """
        result = {}
        for name, tradition in self._traditions.items():
            try:
                result[name] = tradition.compare_with_islamic(principle)
            except Exception as e:
                result[name] = {
                    "parallel": "", "divergent": "",
                    "unique_islamic": "", "unique_tradition": "",
                    "convergence": "", "error": str(e)
                }
        return result

    def get_convergences_on_domain(self, domain: str) -> Dict[str, List[str]]:
        """Get areas where traditions converge on a domain.

        Returns a dict of convergent themes found across traditions.
        """
        all_principles = self.get_principles_for_domain(domain)
        # Collect principle names from all traditions
        convergences: Dict[str, List[str]] = {}
        for tradition_name, principles in all_principles.items():
            for p in principles:
                if isinstance(p, dict) and "name" in p:
                    name = p["name"]
                    if name not in convergences:
                        convergences[name] = []
                    convergences[name].append(tradition_name)
        # Only return principles shared by 3+ traditions
        return {k: v for k, v in convergences.items() if len(v) >= 3}

    def summary(self) -> Dict[str, Any]:
        """Return summary of loaded traditions."""
        return {
            "loaded": len(self._traditions),
            "failed": len(self._load_errors),
            "traditions": self.list_traditions(),
            "failed_modules": list(self._load_errors.keys()),
        }


# ── Module-level singleton ────────────────────────────────────────────────
_registry: Optional[TraditionsRegistry] = None


def get_registry() -> TraditionsRegistry:
    """Get the global TraditionsRegistry singleton."""
    global _registry
    if _registry is None:
        _registry = TraditionsRegistry()
    return _registry


if __name__ == "__main__":
    registry = TraditionsRegistry()
    summary = registry.summary()
    print(f"\n✓ TraditionsRegistry loaded:")
    print(f"  Traditions: {summary['loaded']} loaded, {summary['failed']} failed")
    print(f"  Available: {', '.join(summary['traditions'])}")
    if summary['failed_modules']:
        print(f"  Failed: {', '.join(summary['failed_modules'])}")

    # Test domain query
    ethics = registry.get_principles_for_domain("ethics")
    print(f"\n  Ethics principles by tradition:")
    for trad, principles in ethics.items():
        print(f"    {trad}: {len(principles)} principles")
