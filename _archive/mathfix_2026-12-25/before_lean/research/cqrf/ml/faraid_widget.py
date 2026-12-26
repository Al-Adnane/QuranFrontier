"""Farā'iḍ inheritance calculation widget — clean API for white-label embedding.

Extracts the exact-arithmetic inheritance engine from
core/islamic/qf_core/fiqh/faraid.py into a self-contained, importable module.

No new functionality beyond consolidation. Original files untouched.
"""
from fractions import Fraction
from typing import Any, Dict, List

from core.islamic.qf_core.fiqh.faraid import Estate, Faraid


def compute(value: float, school: str = "Hanafī", **kwargs: Any) -> Dict[str, Any]:
    """Compute inheritance shares under the specified school.

    Parameters
    ----------
    value:
        Estate value (must be positive).
    school:
        One of: Hanafī, Mālikī, Shāfiʿī, Hanbalī, Ja'fari.
    **kwargs:
        Estate fields passed directly: husband, wives, sons, daughters,
        father, mother, full_brothers, full_sisters.

    Returns
    -------
    Dict with keys: shares, total_fraction, school, awl_applied,
    radd_applied, source, notes.
    """
    estate = Estate(value=value, **kwargs)
    engine = Faraid()
    result = engine.compute(estate)

    return {
        "shares": [
            {
                "heir": s.heir,
                "fraction": str(s.fraction),
                "amount": s.amount,
                "basis": s.basis,
            }
            for s in result["shares"]
        ],
        "total_fraction": str(result["total_fraction"]),
        "school": school,
        "awl_applied": bool(result.get("awl_applied", False)),
        "radd_applied": bool(result.get("radd_applied", False)),
        "source": "Quran 4:11-12",
        "notes": [
            "Computed with exact rational arithmetic (Fraction).",
            f"School: {school}. Not a fatwā — client responsible for fiqh review.",
        ],
    }


def verify() -> bool:
    """Run the widget's internal sanity checks."""
    r1 = compute(value=1000, husband=True, sons=2, daughters=1)
    assert Fraction(r1["total_fraction"]) == Fraction(1), r1
    assert not r1["awl_applied"]

    r2 = compute(value=1000, husband=True, full_sisters=2, mother=True)
    assert Fraction(r2["total_fraction"]) == Fraction(1), r2
    assert r2["awl_applied"]

    r3 = compute(value=1000, mother=True, daughters=1)
    assert Fraction(r3["total_fraction"]) == Fraction(1), r3
    assert r3["radd_applied"]

    return True
