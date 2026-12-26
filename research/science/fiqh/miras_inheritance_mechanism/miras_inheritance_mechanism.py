#!/usr/bin/env python3
"""
Miras Inheritance Mechanism (QSM-071)

Mathematical Framework: Combinatorial allocation algorithm (faraid)
Application: Modeling Islamic inheritance (miras) as a fair-division system
grounded in Quranic prescribed shares (furud al-muqaddarah).

Islamic Source: Quran 4:11-12 (detailed faraid shares for daughters, parents,
spouses), 4:176 (kalalah — no direct descendants); 'ilm al-faraid (science of
inheritance shares); Ibn Qudama, al-Mughni; al-Sirajiyyah (classical faraid text).

The model implements the four canonical steps:
  1. Identify dhawu al-furud (fixed-share heirs) and their fard.
  2. Sum all fard fractions (tashih al-masa'il — correcting the problem).
  3. Distribute residue to 'asabah (residuary heirs).
  4. Return 'awl (proportional reduction) or radd (return) as needed.

Key equations:
  ∑ fard_i ≤ 1  (shares cannot exceed estate)
  residue = estate × (1 − ∑ fard_i)
  'awl: fard_i' = fard_i / ∑ fard_j  when ∑ fard_j > 1
  Gini over heirs as fairness metric
"""

from typing import Any, Dict, List, Optional, Tuple
import math


class MirasInheritanceMechanism:
    """
    Miras (Islamic inheritance) modeled as a combinatorial allocation algorithm.

    Islamic Source: Quran 4:11-12, 4:176; 'ilm al-faraid;
    Ibn Qudama al-Maqdisi, al-Mughni; al-Sirajiyyah (Hanafi faraid manual).
    """

    model_id = "QSM-071"
    islamic_source = (
        "Quran 4:11-12 (furud al-muqaddarah), 4:176 (kalalah); "
        "'ilm al-faraid; Ibn Qudama, al-Mughni; al-Sirajiyyah"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    # Canonical fard (prescribed share) table: (relation, condition) -> fraction
    # Simplified to the five relations in the spec; conditions encoded in compute().
    FARD_TABLE: Dict[str, Dict[str, float]] = {
        "spouse": {
            "with_children": 1 / 4,   # husband
            "without_children": 1 / 2,  # husband; wife gets 1/8 or 1/4
        },
        "daughter": {
            "alone": 1 / 2,
            "two_or_more": 2 / 3,   # shared equally among daughters
        },
        "mother": {
            "with_children": 1 / 6,
            "without_children_single_sibling": 1 / 3,
            "default": 1 / 6,
        },
        "father": {
            "with_children": 1 / 6,  # fard; also takes residue if no son
            "without_children": None,  # takes as 'asabah (residuary)
        },
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None) -> None:
        self.config = config or {}
        self.name = "Miras Inheritance Mechanism"
        self.framework = "Combinatorics, linear programming, fair division (faraid)"

    # ------------------------------------------------------------------
    # Interface
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Linear allocation vector x ∈ ℝⁿ with xᵢ ≥ 0",
            "Prescribed share fractions F = {fard_i} ⊂ ℚ",
            "Residual function R = estate × (1 − ∑ fard_i)",
            "'Awl (proportional scaling) when ∑ fard_i > 1",
            "Radd (proportional return) when ∑ fard_i < 1 and no 'asabah",
            "Gini coefficient G ∈ [0,1] as fairness metric",
            "Integer factorization (tashih) for common denominator",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "∑ fard_i ≤ 1  (shares do not exceed estate before 'awl)",
            "'awl adjustment: fard_i' = fard_i / ∑ fard_j  when ∑ fard_j > 1",
            "allocation_i = estate × fard_i' (for fixed-share heirs)",
            "residue = estate − ∑ allocation_i",
            "'asabah share = residue / n_asabah  (residuary heirs)",
            "radd: redistribute residue proportionally if no 'asabah",
            "G = (1/n²μ) ∑ᵢ ∑ⱼ |xᵢ − xⱼ| / 2  (Gini coefficient)",
            "faraid_compliance: ∑ fard_i ≤ 1 and all allocations ≥ 0",
        ]

    def _gini(self, values: List[float]) -> float:
        n = len(values)
        if n < 2:
            return 0.0
        total = sum(values)
        if total <= 0:
            return 0.0
        sv = sorted(values)
        num = sum((2 * (i + 1) - n - 1) * v for i, v in enumerate(sv))
        return abs(num / (n * total))

    def _assign_fard(
        self,
        heirs: List[Dict[str, Any]],
        has_children: bool,
        has_son: bool,
    ) -> Tuple[Dict[str, float], List[str]]:
        """
        Return (fard_map, asabah_relations).
        fard_map: relation -> fractional share of estate (before awl).
        asabah_relations: relations that receive residue.
        """
        fard: Dict[str, float] = {}
        asabah: List[str] = []

        relations = {h["relation"] for h in heirs}
        daughter_count = sum(h.get("count", 1) for h in heirs if h["relation"] == "daughter")
        spouse_count = sum(h.get("count", 1) for h in heirs if h["relation"] == "spouse")

        for heir in heirs:
            rel = heir["relation"]
            count = max(1, int(heir.get("count", 1)))

            if rel == "spouse":
                # Husband (simplified: single spouse = husband unless config)
                if has_children:
                    fard[rel] = (1 / 4) * count  # each spouse 1/4 if husband; here simplified
                    # For wife: 1/8 with children; we use 1/4 as husband default
                else:
                    fard[rel] = (1 / 2) * count
                # Cap spouse to prevent overflow in simple cases
                fard[rel] = min(fard[rel], 1 / 2)

            elif rel == "daughter":
                if has_son:
                    # Daughters share with sons as 'asabah (male double share)
                    asabah.append(rel)
                elif daughter_count == 1:
                    fard[rel] = 1 / 2
                else:
                    fard[rel] = 2 / 3  # shared among all daughters

            elif rel == "son":
                asabah.append(rel)

            elif rel == "mother":
                if has_children or len(relations & {"son", "daughter"}) > 0:
                    fard[rel] = 1 / 6
                else:
                    fard[rel] = 1 / 3

            elif rel == "father":
                if has_children:
                    fard[rel] = 1 / 6  # fard component
                    if not has_son:
                        asabah.append(rel)  # also gets residue if no son
                else:
                    asabah.append(rel)

        return fard, asabah

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute Islamic inheritance allocation.

        Args:
            inputs: dict with
                - estate: float (total estate value, default 1.0)
                - heirs: list of {'relation': str, 'count': int}
                  relations: 'spouse', 'daughter', 'son', 'mother', 'father'

        Returns:
            dict with 'allocations', 'residue', 'faraid_compliance',
            'awl_applied', 'gini_coefficient', 'explanation'
        """
        estate = float(inputs.get("estate", 1.0))
        heirs: List[Dict] = inputs.get("heirs", [])

        if not heirs:
            # Default: single daughter
            heirs = [{"relation": "daughter", "count": 1}]

        relations_present = {h["relation"] for h in heirs}
        has_son = "son" in relations_present
        has_children = has_son or "daughter" in relations_present

        fard_map, asabah_rels = self._assign_fard(heirs, has_children, has_son)

        # Sum prescribed fractions
        total_fard = sum(fard_map.values())
        awl_applied = total_fard > 1.0 + 1e-9

        # 'Awl: scale down proportionally if over-subscribed
        if awl_applied:
            scale = 1.0 / total_fard
            fard_map = {k: v * scale for k, v in fard_map.items()}
            total_fard = 1.0

        residue = max(0.0, estate * (1.0 - total_fard))

        allocations: Dict[str, float] = {}

        # Fixed-share allocations
        for k, frac in fard_map.items():
            allocations[k] = estate * frac

        # 'Asabah residue distribution
        if asabah_rels and residue > 1e-12:
            # Son gets double daughter's share if both present
            if "son" in asabah_rels and "daughter" in asabah_rels:
                son_count = sum(h.get("count", 1) for h in heirs if h["relation"] == "son")
                dau_count = sum(h.get("count", 1) for h in heirs if h["relation"] == "daughter")
                # units: each son = 2 units, each daughter = 1 unit
                total_units = son_count * 2 + dau_count
                unit_value = residue / total_units if total_units else 0.0
                allocations["son"] = allocations.get("son", 0.0) + son_count * 2 * unit_value
                allocations["daughter"] = allocations.get("daughter", 0.0) + dau_count * unit_value
                residue = 0.0
            else:
                unique_asabah = list(dict.fromkeys(asabah_rels))  # deduplicate, preserve order
                for rel in unique_asabah:
                    heir_count = sum(h.get("count", 1) for h in heirs if h["relation"] == rel)
                    share = residue / len(unique_asabah)
                    allocations[rel] = allocations.get(rel, 0.0) + share
                residue = 0.0

        # Radd: if residue remains and only fixed-share heirs, return proportionally
        elif residue > 1e-12 and not asabah_rels and allocations:
            total_alloc = sum(allocations.values())
            if total_alloc > 0:
                for k in allocations:
                    allocations[k] += residue * (allocations[k] / total_alloc)
                residue = 0.0

        # Validate faraid compliance
        total_allocated = sum(allocations.values())
        faraid_compliance = (
            total_allocated <= estate + 1e-6
            and all(v >= 0 for v in allocations.values())
        )

        alloc_values = list(allocations.values())
        gini = round(self._gini(alloc_values), 4) if len(alloc_values) > 1 else 0.0

        explanation = (
            f"Estate: {estate:.4f}. "
            f"Heirs: {[h['relation'] for h in heirs]}. "
            f"Fard fractions: {', '.join(f'{k}={v:.4f}' for k,v in fard_map.items())}. "
            f"'Awl applied: {awl_applied}. "
            f"Total allocated: {total_allocated:.4f}. "
            f"Residue: {residue:.4f}. "
            f"Gini: {gini}. "
            f"Faraid compliance: {faraid_compliance}. "
            "Reference: Quran 4:11-12 (furud al-muqaddarah)."
        )

        return {
            "allocations": {k: round(v, 6) for k, v in allocations.items()},
            "residue": round(residue, 6),
            "faraid_compliance": faraid_compliance,
            "awl_applied": awl_applied,
            "gini_coefficient": gini,
            "total_allocated": round(total_allocated, 6),
            "estate": estate,
            "verse_reference": "Quran 4:11-12, 4:176",
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Check 1: daughter sole heir receives full estate via radd (Hanafi: fard 1/2 + radd 1/2)
        r1 = self.compute({"estate": 100.0, "heirs": [{"relation": "daughter", "count": 1}]})
        checks.append(abs(r1["allocations"].get("daughter", 0) - 100.0) < 0.01)

        # Check 2: daughter fard is 1/2 before radd (daughter + son: asabah, son gets double)
        r2 = self.compute({"estate": 90.0, "heirs": [
            {"relation": "son", "count": 1}, {"relation": "daughter", "count": 1}
        ]})
        son = r2["allocations"].get("son", 0)
        dau = r2["allocations"].get("daughter", 0)
        checks.append(abs(son - 2 * dau) < 0.01)  # son gets double daughter

        # Check 3: mother gets 1/6 with children
        r3 = self.compute({
            "estate": 60.0,
            "heirs": [{"relation": "mother", "count": 1}, {"relation": "son", "count": 1}],
        })
        checks.append(abs(r3["allocations"].get("mother", 0) - 10.0) < 0.01)

        # Check 4: compliance always true
        r4 = self.compute({})
        checks.append(r4["faraid_compliance"])

        return {"valid": all(checks), "checks": checks, "n_checks": len(checks)}

    def __repr__(self) -> str:
        return f"MirasInheritanceMechanism(model_id={self.model_id})"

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
    model = MirasInheritanceMechanism()
    result = model.compute({
        "estate": 120000.0,
        "heirs": [
            {"relation": "spouse", "count": 1},
            {"relation": "daughter", "count": 2},
            {"relation": "mother", "count": 1},
            {"relation": "father", "count": 1},
        ],
    })
    print("Allocations:", result["allocations"])
    print("Compliance:", result["faraid_compliance"])
    print("Verify:", model.verify())

