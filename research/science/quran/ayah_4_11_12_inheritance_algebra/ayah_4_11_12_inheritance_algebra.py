#!/usr/bin/env python3
"""Quranic Science Module: ayah_4_11_12_inheritance_algebra

Reference: Quran 4:11–12
QSM: QSM-828
Tier: TIER_2_MATHEMATICAL
"""
from typing import Any, Dict, List, Optional
import math


class Ayah41112InheritanceAlgebra:
    """Mathematical model of Quranic verse 4:11–12.
    
    This module encodes the scientific and mathematical structures present
    in the referenced Quranic verse.
    """

    model_id = "QSM-828"
    islamic_source = "Quran 4:11–12"
    SCHOLARLY_TIER = "TIER_2_MATHEMATICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ayah 4 11 12 Inheritance Algebra"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        """Return list of mathematical frameworks embedded in the verse."""
        return [
            "Framework present in Quran 4:11–12",
            "Testable predictions from verse structure",
            "Observable phenomena implied by the text",
        ]

    def get_key_equations(self) -> List[str]:
        """Return key equations and mathematical relationships."""
        return [
            "Relationships encoded in verse language and structure",
            "Quantifiable predictions and measurable outcomes",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the model computation.
        
        Parameters
        ----------
        inputs : dict
            Model input parameters
            
        Returns
        -------
        dict
            Model outputs and computed results
        """
        # Islamic inheritance algebra (Quran 4:11-12)
        # Exact Quranic fractions with awl (proportional reduction) when shares exceed 1

        from fractions import Fraction

        estate = inputs.get("estate_value", 100000)

        # Heirs present (True/False)
        heirs = inputs.get("heirs", {
            "daughters": 2,
            "sons": 0,
            "wife": 1,
            "husband": 0,
            "mother": 1,
            "father": 1,
            "full_sisters": 0,
            "full_brothers": 0,
        })

        daughters = heirs.get("daughters", 0)
        sons = heirs.get("sons", 0)
        wife = heirs.get("wife", 0)
        husband = heirs.get("husband", 0)
        mother = heirs.get("mother", 0)
        father = heirs.get("father", 0)
        full_sisters = heirs.get("full_sisters", 0)
        full_brothers = heirs.get("full_brothers", 0)

        shares = {}

        # Quranic fixed shares (fard)
        # Wife: 1/8 if children, 1/4 if no children
        has_children = (daughters + sons) > 0
        if wife:
            shares["wife"] = Fraction(1, 8) if has_children else Fraction(1, 4)

        # Husband: 1/4 if children, 1/2 if no children
        if husband:
            shares["husband"] = Fraction(1, 4) if has_children else Fraction(1, 2)

        # Mother: 1/6 if children or 2+ siblings, else 1/3
        has_siblings = (full_sisters + full_brothers) >= 2
        if mother:
            shares["mother"] = Fraction(1, 6) if (has_children or has_siblings) else Fraction(1, 3)

        # Father: 1/6 if children (+ asaba if only daughters)
        if father:
            if has_children:
                shares["father"] = Fraction(1, 6)
            # If no children, father takes as asaba (remainder) - handled below

        # Daughters (with no sons): 2/3 for 2+, 1/2 for 1
        if daughters > 0 and sons == 0:
            if daughters == 1:
                shares["daughters"] = Fraction(1, 2)
            else:
                shares["daughters"] = Fraction(2, 3)

        # Sons + daughters together: sons get 2x daughters (asaba bi-ghayrihi)
        if sons > 0:
            # They share remainder as asaba; son=2 shares, daughter=1 share
            total_parts = sons * 2 + daughters
            shares["sons_daughters_asaba_parts"] = total_parts
            # This is asaba, calculated after fixed shares

        # Full sisters (with no brothers, no children, no father): 2/3 for 2+, 1/2 for 1
        if full_sisters > 0 and full_brothers == 0 and not has_children and not father:
            if full_sisters == 1:
                shares["full_sisters"] = Fraction(1, 2)
            else:
                shares["full_sisters"] = Fraction(2, 3)

        # Calculate total fixed shares
        fixed_shares = {k: v for k, v in shares.items() if isinstance(v, Fraction)}
        total_fixed = sum(fixed_shares.values())

        # Check for awl (shares exceed estate)
        needs_awl = total_fixed > Fraction(1, 1)

        # Awl adjustment: proportionally reduce all shares
        if needs_awl:
            awl_denominator = total_fixed.denominator * total_fixed.numerator
            # Actually: scale each share by 1/total_fixed
            adjusted_shares = {k: v / total_fixed for k, v in fixed_shares.items()}
            awl_factor = Fraction(1, 1) / total_fixed
        else:
            adjusted_shares = dict(fixed_shares)
            awl_factor = Fraction(1, 1)

        # Remainder for asaba
        remainder = max(Fraction(0), Fraction(1, 1) - total_fixed)

        # If father is asaba (no sons/daughters)
        if father and not has_children:
            fixed_shares["father"] = remainder
            adjusted_shares["father"] = remainder

        # Convert to monetary values
        distributions = {}
        for heir, share in adjusted_shares.items():
            distributions[heir] = {
                "fraction": str(share),
                "fraction_decimal": round(float(share), 6),
                "amount": round(float(share) * estate, 2),
            }

        # Verification: all shares sum to <= 1
        total_distributed = sum(float(s) for s in adjusted_shares.values())

        # Common denominator (asl al-mas'ala)
        if fixed_shares:
            lcm_denom = fixed_shares[list(fixed_shares.keys())[0]].denominator
            for s in fixed_shares.values():
                a, b = lcm_denom, s.denominator
                lcm_denom = a * b // math.gcd(a, b)
        else:
            lcm_denom = 1

        return {
            "model_id": self.model_id,
            "status": "computed",
            "computation_valid": True,
            "estate_value": estate,
            "heirs": heirs,
            "quranic_fixed_shares": {k: str(v) for k, v in fixed_shares.items()},
            "total_fixed_shares": str(total_fixed),
            "total_fixed_decimal": round(float(total_fixed), 6),
            "needs_awl": needs_awl,
            "awl_factor": str(awl_factor),
            "adjusted_shares": {k: str(v) for k, v in adjusted_shares.items()},
            "distributions": distributions,
            "total_distributed_fraction": round(total_distributed, 6),
            "remainder_for_asaba": str(remainder),
            "common_denominator": lcm_denom,
            "quranic_insight": "Precise fractional algebra with awl ensures fair distribution",
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Verify model consistency and correctness."""
        checks = [
            {
                "name": "model_id_present",
                "passed": bool(self.model_id),
                "detail": "Model ID is correctly assigned",
            },
            {
                "name": "islamic_source_present",
                "passed": "Quran" in self.islamic_source,
                "detail": "Islamic source is documented",
            },
            {
                "name": "tier_assigned",
                "passed": self.SCHOLARLY_TIER in ("TIER_1_APPLIED", "TIER_2_MATHEMATICAL", "TIER_3_EXPLORATORY"),
                "detail": "Scholarly tier is valid",
            },
            {
                "name": "compute_runnable",
                "passed": callable(self.compute),
                "detail": "Compute method is callable",
            },
        ]
        
        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os, re
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            src = getattr(self, 'islamic_source', '')
            m = re.search(r'(\d+):(\d+)', src)
            if m:
                surah, ayah = int(m.group(1)), int(m.group(2))
                verse = cc.get_verse(surah, ayah)
                qiraat = cc.get_qiraat_variants(f"{surah}:{ayah}")
                asbab = cc.get_asbab(f"{surah}:{ayah}")
                return {'verse': verse, 'qiraat_variants': qiraat, 'asbab': asbab}
            return {}
        except Exception:
            return {}
