"""Faraid — Islamic inheritance shares, exact rational arithmetic.

RULE. Source: Quran 4:11-12 enumerates the fixed shares (1/2, 1/4, 1/8,
1/3, 2/3, 1/6). Awl (proportional reduction when shares sum past 1) and
radd (return of surplus when they fall short with no residuary heir) are
the classical juristic completions from the era of Umar ibn al-Khattab.
"""
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Dict, List, Optional

SOURCE = "Quran 4:11-12"


@dataclass
class Estate:
    value: float
    husband: bool = False
    wives: int = 0            # 0..4
    sons: int = 0
    daughters: int = 0
    father: bool = False
    mother: bool = False
    full_brothers: int = 0
    full_sisters: int = 0

    def __post_init__(self):
        if self.husband and self.wives:
            raise ValueError("deceased cannot leave both husband and wives")
        if not 0 <= self.wives <= 4:
            raise ValueError("wives must be 0..4")
        for name in ("sons", "daughters", "full_brothers", "full_sisters"):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} must be >= 0")
        if self.value <= 0:
            raise ValueError("estate value must be positive")


@dataclass
class Share:
    heir: str
    fraction: Fraction
    amount: float
    basis: str


class Faraid:
    kind = "RULE"
    source = SOURCE

    def compute(self, e: Estate) -> Dict:
        fixed: List[Share] = []
        has_children = e.sons > 0 or e.daughters > 0
        siblings = e.full_brothers + e.full_sisters

        if e.husband:
            f = Fraction(1, 4) if has_children else Fraction(1, 2)
            fixed.append(Share("husband", f, 0.0, "4:12 husband"))
        if e.wives:
            total = Fraction(1, 8) if has_children else Fraction(1, 4)
            per = total / e.wives
            for i in range(e.wives):
                label = "wife" if e.wives == 1 else f"wife_{i+1}"
                fixed.append(Share(label, per, 0.0, "4:12 wives (shared)"))
        if e.mother:
            f = Fraction(1, 6) if (has_children or siblings >= 2) else Fraction(1, 3)
            fixed.append(Share("mother", f, 0.0, "4:11 mother"))
        if e.father:
            fixed.append(Share("father", Fraction(1, 6), 0.0, "4:11 father (fixed part)"))
        if e.daughters and not e.sons:
            total = Fraction(1, 2) if e.daughters == 1 else Fraction(2, 3)
            per = total / e.daughters
            for i in range(e.daughters):
                label = "daughter" if e.daughters == 1 else f"daughter_{i+1}"
                fixed.append(Share(label, per, 0.0, "4:11 daughters"))
        # Full sisters take fixed shares only with no children, no father.
        if e.full_sisters and not e.full_brothers and not has_children and not e.father:
            total = Fraction(1, 2) if e.full_sisters == 1 else Fraction(2, 3)
            per = total / e.full_sisters
            for i in range(e.full_sisters):
                label = "sister" if e.full_sisters == 1 else f"sister_{i+1}"
                fixed.append(Share(label, per, 0.0, "4:176 sisters"))

        total_fixed = sum((s.fraction for s in fixed), Fraction(0))
        awl = total_fixed > 1
        radd = False
        residuary: List[Share] = []

        if awl:
            # Awl: every fixed share scaled by 1/total so they sum to 1.
            fixed = [Share(s.heir, s.fraction / total_fixed, 0.0,
                           s.basis + " (awl)") for s in fixed]
        else:
            remainder = Fraction(1) - total_fixed
            if e.sons:
                units = 2 * e.sons + e.daughters   # 4:11 male = 2x female
                per_unit = remainder / units
                for i in range(e.sons):
                    label = "son" if e.sons == 1 else f"son_{i+1}"
                    residuary.append(Share(label, 2 * per_unit, 0.0, "4:11 asaba 2:1"))
                for i in range(e.daughters):
                    label = "daughter" if e.daughters == 1 else f"daughter_{i+1}"
                    residuary.append(Share(label, per_unit, 0.0, "4:11 asaba 2:1"))
            elif e.father:
                for s in fixed:
                    if s.heir == "father":
                        s.fraction += remainder
                        s.basis = "4:11 father (fixed + residue)"
                        break
            elif e.full_brothers:
                units = 2 * e.full_brothers + e.full_sisters
                per_unit = remainder / units
                for i in range(e.full_brothers):
                    label = "brother" if e.full_brothers == 1 else f"brother_{i+1}"
                    residuary.append(Share(label, 2 * per_unit, 0.0, "4:176 asaba 2:1"))
                for i in range(e.full_sisters):
                    label = "sister" if e.full_sisters == 1 else f"sister_{i+1}"
                    residuary.append(Share(label, per_unit, 0.0, "4:176 asaba 2:1"))
            elif remainder > 0 and fixed:
                # Radd: surplus returns to fixed heirs pro rata, spouses excluded.
                radd = True
                eligible = [s for s in fixed if s.heir not in ("husband",)
                            and not s.heir.startswith("wife")]
                pool = sum((s.fraction for s in eligible), Fraction(0))
                if pool > 0:
                    for s in eligible:
                        s.fraction += remainder * (s.fraction / pool)
                        s.basis += " (radd)"

        shares = fixed + residuary
        for s in shares:
            s.amount = round(float(s.fraction) * e.value, 2)

        total = sum((s.fraction for s in shares), Fraction(0))
        return {
            "shares": shares,
            "awl_applied": awl,
            "radd_applied": radd,
            "total_fraction": total,
            "distributed": round(float(total) * e.value, 2),
            "source": SOURCE,
        }

    def verify(self) -> bool:
        # Classic awl case (al-Umariyyatan family): husband + 2 sisters + mother
        r = self.compute(Estate(value=100, husband=True, full_sisters=2, mother=True))
        assert r["awl_applied"] and r["total_fraction"] == 1
        # Standard: wife + 2 sons + 1 daughter, everything distributes
        r = self.compute(Estate(value=100, wives=1, sons=2, daughters=1))
        assert r["total_fraction"] == 1 and not r["awl_applied"]
        # Radd: mother + 1 daughter only
        r = self.compute(Estate(value=100, mother=True, daughters=1))
        assert r["radd_applied"] and r["total_fraction"] == 1
        return True
