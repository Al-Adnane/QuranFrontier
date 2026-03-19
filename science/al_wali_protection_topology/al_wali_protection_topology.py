#!/usr/bin/env python3
"""AlWaliProtectionTopology: Al-Wali as topological winding number shield.

Al-Wali (الولي, The Protector/Guardian) is modelled as a topological winding
number W(C, p). A closed curve C encircling point p with non-zero winding number
|W| >= 1 represents divine walayah (guardianship) protecting the enclosed region.
The protection is topologically robust — cannot be removed by continuous deformation.
"""
from typing import Any, Dict, List, Optional
import math


class AlWaliProtectionTopology:
    """Topological winding number model grounded in Al-Wali (The Protector).

    Islamic source: Quran Al-Baqarah:257 and Al-Jathiyah:19 — Allah is the
    Protector of the believers. Al-Wali is formalised as the winding number
    W(C,p) = (1/2pi) * oint dtheta; |W| >= 1 = protected region.
    """

    model_id = "QSM-597"
    islamic_source = "Quran Al-Baqarah:257; Al-Jathiyah:19 (Al-Wali — protector of believers)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Wali Protection Topology"
        self.framework = "Winding number, topological protection, walayah as non-zero index"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Winding number: W(C, p) = (1/2pi) * oint_C d(theta)",
            "Protection condition: |W(C, p)| >= 1",
            "Topological invariance: W unchanged under continuous deformation",
            "Circle winding: W = n for curve winding n times around p",
            "Walayah: non-zero winding = divine guardianship over enclosed point",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "W(C, p) = (1/2pi) * sum_i delta_theta_i  (discrete approximation)",
            "protected = |W| >= 1",
            "winding_angle = atan2(y_i - p_y, x_i - p_x)",
            "total_winding = (final_angle - initial_angle) / (2*pi)",
            "walayah_strength = |W|  (integer, topological charge)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute winding number of a polygonal curve around a point.

        Parameters
        ----------
        inputs:
            curve_x : List[float] — x-coordinates of closed curve vertices (default: unit circle, 36 pts).
            curve_y : List[float] — y-coordinates of closed curve vertices.
            point_x : float       — x-coordinate of protected point (default 0.0).
            point_y : float       — y-coordinate of protected point (default 0.0).

        Returns
        -------
        dict with keys:
            winding_number : integer winding number W(C, p).
            is_protected   : bool, |winding_number| >= 1.
            walayah_strength : |winding_number|.
            total_angle    : total angle swept in radians.
        """
        import math

        # Default: unit circle with 36 points
        if "curve_x" not in inputs:
            n_pts = 36
            angles = [2 * math.pi * k / n_pts for k in range(n_pts)]
            curve_x = [math.cos(a) for a in angles]
            curve_y = [math.sin(a) for a in angles]
        else:
            curve_x = [float(v) for v in inputs["curve_x"]]
            curve_y = [float(v) for v in inputs["curve_y"]]

        px = float(inputs.get("point_x", 0.0))
        py = float(inputs.get("point_y", 0.0))

        n = len(curve_x)
        total_angle = 0.0
        for i in range(n):
            x0 = curve_x[i] - px
            y0 = curve_y[i] - py
            x1 = curve_x[(i + 1) % n] - px
            y1 = curve_y[(i + 1) % n] - py
            # Cross and dot products to find signed angle between consecutive vectors
            cross = x0 * y1 - y0 * x1
            dot = x0 * x1 + y0 * y1
            angle = math.atan2(cross, dot)
            total_angle += angle

        winding_number = round(total_angle / (2 * math.pi))
        is_protected = abs(winding_number) >= 1
        walayah_strength = abs(winding_number)

        return {
            "winding_number": winding_number,
            "is_protected": is_protected,
            "walayah_strength": walayah_strength,
            "total_angle": total_angle,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Unit circle around origin should have winding number 1
        r = self.compute({})
        checks.append({
            "name": "unit_circle_winding_one",
            "passed": r["winding_number"] == 1,
            "detail": "Unit circle has winding number 1 around origin",
        })

        checks.append({
            "name": "origin_is_protected",
            "passed": r["is_protected"] is True,
            "detail": "Origin inside unit circle is protected",
        })

        # Point outside circle — use point at (2, 0) outside unit circle
        r2 = self.compute({"point_x": 2.0, "point_y": 0.0})
        checks.append({
            "name": "external_point_not_protected",
            "passed": r2["winding_number"] == 0,
            "detail": "Point outside curve has winding number 0",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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
