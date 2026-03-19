#!/usr/bin/env python3
"""SujudContactGeometry: Prostration contact mechanics via convex hull support polygon.

Sujud (سجود) is prostration on seven body parts as described in Sahih Bukhari.
This module models the support polygon formed by the contact points, computes
its area via the shoelace formula, and derives a stability index from the
centroid's distance to the polygon boundary.
"""
from typing import Any, Dict, List, Optional
import math


class SujudContactGeometry:
    """Contact geometry model for Islamic prostration.

    Islamic source: Sahih Bukhari 809 — "I was ordered to prostrate on
    seven bones: the forehead (and pointed to his nose), the two hands,
    the two knees, and the toes of both feet."
    """

    model_id = "QSM-205"
    islamic_source = "Sahih Bukhari — prostration on 7 bones"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    DEFAULT_CONTACT_POINTS = [
        [0.0, 0.0, 0.0],      # forehead
        [0.0, 0.05, 0.0],     # nose
        [-0.3, 0.2, 0.0],     # left_palm
        [0.3, 0.2, 0.0],      # right_palm
        [-0.2, 0.5, 0.0],     # left_knee
        [0.2, 0.5, 0.0],      # right_knee
        [-0.2, 0.8, 0.0],     # left_toe
    ]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sujud Contact Geometry"
        self.framework = "Contact mechanics, convex hull of support polygon"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Support polygon: convex hull of contact point projections onto floor plane",
            "Shoelace area: A = 0.5|Σ(xᵢyᵢ₊₁ - xᵢ₊₁yᵢ)|",
            "Centroid: (x̄, ȳ) = (Σxᵢ/n, Σyᵢ/n)",
            "Stability index: min_dist_to_boundary / max_dist_to_boundary",
            "Sujud score: tanh(stability_index)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "A = 0.5|Σ(xᵢyᵢ₊₁ - xᵢ₊₁yᵢ)|  (shoelace formula)",
            "centroid = (mean(x), mean(y), mean(z))",
            "stability = min_dist_centroid_to_edge / max_dist_centroid_to_vertex",
            "sujud_score = tanh(stability_index)",
        ]

    @staticmethod
    def _convex_hull_2d(points: List[List[float]]) -> List[List[float]]:
        """Compute convex hull using Graham scan on 2D x,y projections."""
        pts = [(p[0], p[1]) for p in points]
        # Remove duplicates
        pts = list({(round(x, 10), round(y, 10)) for x, y in pts})
        if len(pts) < 3:
            return [[p[0], p[1]] for p in pts]

        # Find lowest-leftmost point
        pivot = min(pts, key=lambda p: (p[1], p[0]))

        def polar_angle(p):
            dx = p[0] - pivot[0]
            dy = p[1] - pivot[1]
            return math.atan2(dy, dx)

        def dist(p):
            return (p[0] - pivot[0]) ** 2 + (p[1] - pivot[1]) ** 2

        sorted_pts = sorted(pts, key=lambda p: (polar_angle(p), dist(p)))

        hull = [sorted_pts[0], sorted_pts[1]]
        for p in sorted_pts[2:]:
            while len(hull) > 1:
                o = hull[-2]
                a = hull[-1]
                cross = (a[0] - o[0]) * (p[1] - o[1]) - (a[1] - o[1]) * (p[0] - o[0])
                if cross <= 0:
                    hull.pop()
                else:
                    break
            hull.append(p)

        return [[p[0], p[1]] for p in hull]

    @staticmethod
    def _shoelace_area(polygon: List[List[float]]) -> float:
        """Compute area of polygon using shoelace formula."""
        n = len(polygon)
        if n < 3:
            return 0.0
        area = 0.0
        for i in range(n):
            j = (i + 1) % n
            area += polygon[i][0] * polygon[j][1]
            area -= polygon[j][0] * polygon[i][1]
        return abs(area) / 2.0

    @staticmethod
    def _point_to_segment_dist(px: float, py: float,
                                ax: float, ay: float,
                                bx: float, by: float) -> float:
        """Distance from point (px,py) to segment (ax,ay)-(bx,by)."""
        dx = bx - ax
        dy = by - ay
        len_sq = dx * dx + dy * dy
        if len_sq == 0:
            return math.sqrt((px - ax) ** 2 + (py - ay) ** 2)
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / len_sq))
        proj_x = ax + t * dx
        proj_y = ay + t * dy
        return math.sqrt((px - proj_x) ** 2 + (py - proj_y) ** 2)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute contact geometry of Sujud.

        Parameters
        ----------
        inputs:
            contact_points : list of [x, y, z] coordinates (default 7 sujud points)

        Returns
        -------
        dict with keys:
            n_contact_points, centroid, support_area, stability_index, sujud_score
        """
        contact_points: List = inputs.get("contact_points", self.DEFAULT_CONTACT_POINTS)

        if not contact_points:
            contact_points = self.DEFAULT_CONTACT_POINTS

        n_contact_points = len(contact_points)

        # Centroid
        cx = sum(p[0] for p in contact_points) / n_contact_points
        cy = sum(p[1] for p in contact_points) / n_contact_points
        cz = sum(p[2] for p in contact_points) / n_contact_points
        centroid = [cx, cy, cz]

        # Convex hull in 2D (x, y plane)
        hull = self._convex_hull_2d(contact_points)

        # Support area
        support_area = self._shoelace_area(hull)

        # Stability index: min dist from centroid to hull edge / max dist from centroid to hull vertex
        if len(hull) < 2:
            stability_index = 0.0
        else:
            min_dist = float("inf")
            n_hull = len(hull)
            for i in range(n_hull):
                j = (i + 1) % n_hull
                d = self._point_to_segment_dist(cx, cy,
                                                 hull[i][0], hull[i][1],
                                                 hull[j][0], hull[j][1])
                min_dist = min(min_dist, d)

            max_dist = max(
                math.sqrt((cx - v[0]) ** 2 + (cy - v[1]) ** 2)
                for v in hull
            )

            if max_dist < 1e-12:
                stability_index = 0.0
            else:
                stability_index = min_dist / max_dist

        sujud_score = math.tanh(stability_index)

        return {
            "n_contact_points": n_contact_points,
            "centroid": centroid,
            "support_area": support_area,
            "stability_index": stability_index,
            "sujud_score": sujud_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({})

        # Check 1: 7 contact points
        checks.append({
            "name": "seven_contact_points",
            "passed": result["n_contact_points"] == 7,
            "detail": "Default sujud has 7 contact points (Hadith-prescribed)",
        })

        # Check 2: support_area > 0
        checks.append({
            "name": "positive_support_area",
            "passed": result["support_area"] > 0.0,
            "detail": "Contact polygon has positive area",
        })

        # Check 3: sujud_score in [0, 1)
        checks.append({
            "name": "sujud_score_range",
            "passed": 0.0 <= result["sujud_score"] < 1.0,
            "detail": "Sujud score is a valid tanh measure",
        })

        # Check 4: stability_index >= 0
        checks.append({
            "name": "stability_non_negative",
            "passed": result["stability_index"] >= 0.0,
            "detail": "Stability index is non-negative",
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
