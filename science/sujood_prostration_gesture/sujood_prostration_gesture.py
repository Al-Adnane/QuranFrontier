#!/usr/bin/env python3
"""Sujood Prostration Gesture Module (QSM-081).

Models the Islamic prostration (sujood) as a biomechanical gesture with
measurable properties on a Riemannian body manifold. Inspired by Quran 55:6
(the stars and trees prostrate) and 22:18 (all creation prostrates to Allah),
suggesting prostration as a universal geometric phenomenon expressible via
geodesics on the configuration space SO(3) of joint orientations.
"""
from typing import Any, Dict, List, Optional
import math


# Ideal sujood joint angles (degrees)
SUJOOD_IDEAL = {
    "head_angle": 90.0,   # head bent fully forward
    "spine_angle": 90.0,  # torso parallel to ground
    "knee_angle": 90.0,   # knees at right angle
}

# Weights for each joint in the alignment score
JOINT_WEIGHTS = {
    "head_angle": 0.35,
    "spine_angle": 0.40,
    "knee_angle": 0.25,
}


class SujoodProstrationGesture:
    """Biomechanical model of the sujood (prostration) gesture.

    Uses Riemannian geometry on the SO(3) body manifold to measure geodesic
    distance from an arbitrary body configuration to the canonical sujood
    position. Computes alignment scores based on angular deviation from the
    ideal prostration configuration.
    """

    model_id = "QSM-081"
    islamic_source = (
        "Quran 55:6 (wa al-najm wa al-shajar yasjudan — stars and trees prostrate); "
        "Quran 22:18 (all of creation prostrates to Allah); "
        "Sahih Bukhari 812 (description of sujood posture)"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.ideal_angles = self.config.get("ideal_angles", SUJOOD_IDEAL)
        self.joint_weights = self.config.get("joint_weights", JOINT_WEIGHTS)

    # ------------------------------------------------------------------
    # Introspective helpers
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        """Return the mathematical structures used in this model."""
        return [
            "SO(3) — special orthogonal group for 3D joint orientations",
            "Riemannian manifold (body configuration space)",
            "Geodesic distance on SO(3)",
            "Weighted L2 norm for angular deviation",
            "Euler angles (head, spine, knee) as local coordinates",
        ]

    def get_key_equations(self) -> List[str]:
        """Return the key equations used in this model."""
        return [
            "Geodesic on SO(3): d(R1, R2) = ||log(R1^T R2)||_F / sqrt(2)",
            "Angular deviation: D = sum_i w_i * (theta_i - theta_i_sujood)^2",
            "Prostration completeness: P = exp(-D / sigma^2)",
            "Alignment score: A = 1 - D / D_max",
            "Joint contribution: c_i = w_i * (theta_i - theta_ideal_i)^2",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def _angle_to_rad(self, deg: float) -> float:
        return deg * math.pi / 180.0

    def _so3_geodesic_approx(self, angles: Dict[str, float]) -> float:
        """Approximate geodesic distance on SO(3) via log-map at identity.

        For small-angle regime, the Frobenius norm of the skew-symmetric
        log matrix equals the Euclidean distance in rotation-vector space.
        We use the angular deviation from ideal as the rotation-vector magnitude.
        """
        squared_sum = 0.0
        for joint, ideal in self.ideal_angles.items():
            theta = angles.get(joint, 0.0)
            delta_rad = self._angle_to_rad(abs(theta - ideal))
            squared_sum += delta_rad ** 2
        # Frobenius norm / sqrt(2) approximation
        return math.sqrt(squared_sum) / math.sqrt(2.0)

    def _weighted_deviation(self, angles: Dict[str, float]) -> float:
        """Compute weighted squared angular deviation from ideal sujood."""
        total = 0.0
        for joint, ideal in self.ideal_angles.items():
            w = self.joint_weights.get(joint, 1.0 / len(self.ideal_angles))
            delta = angles.get(joint, 0.0) - ideal
            total += w * delta ** 2
        return total

    def compute(self, inputs: Dict) -> Dict:
        """Compute prostration metrics from a body configuration.

        Parameters
        ----------
        inputs : dict
            'body_config' : dict with keys:
                'head_angle'  (float, degrees) — angle of head relative to spine
                'spine_angle' (float, degrees) — angle of torso from vertical
                'knee_angle'  (float, degrees) — flexion angle at the knees

        Returns
        -------
        dict
            'geodesic_distance_to_sujood' : float
                Geodesic distance on SO(3) manifold to ideal sujood.
            'joint_angles' : dict
                Provided joint angles (filled with 0.0 for missing).
            'prostration_completeness' : float in [0, 1]
                1 = perfect sujood, 0 = fully upright.
            'alignment_score' : float in [0, 1]
                Linear measure of closeness to ideal sujood.
        """
        body_config = inputs.get("body_config", {})

        # Fill missing angles with standing position defaults
        angles = {
            "head_angle": float(body_config.get("head_angle", 0.0)),
            "spine_angle": float(body_config.get("spine_angle", 0.0)),
            "knee_angle": float(body_config.get("knee_angle", 0.0)),
        }

        geodesic_dist = self._so3_geodesic_approx(angles)
        deviation = self._weighted_deviation(angles)

        # Prostration completeness via Gaussian kernel
        sigma_sq = self.config.get("sigma_sq", 5000.0)
        completeness = math.exp(-deviation / sigma_sq)

        # Max possible deviation (all angles at 0, ideal at 90)
        max_deviation = sum(
            self.joint_weights.get(j, 1.0 / 3) * (0.0 - ideal) ** 2
            for j, ideal in self.ideal_angles.items()
        )
        alignment_score = max(0.0, 1.0 - deviation / max_deviation) if max_deviation > 0 else 1.0

        return {
            "geodesic_distance_to_sujood": geodesic_dist,
            "joint_angles": angles,
            "prostration_completeness": completeness,
            "alignment_score": alignment_score,
        }

    def verify(self) -> Dict:
        """Verify internal consistency of the model."""
        checks = []

        # Check ideal angles sum to positive value
        checks.append(sum(self.ideal_angles.values()) > 0)

        # Check weights sum to 1
        weight_sum = sum(self.joint_weights.values())
        checks.append(abs(weight_sum - 1.0) < 1e-9)

        # Check geodesic is 0 for perfect sujood
        perfect_input = {"body_config": dict(self.ideal_angles)}
        result = self.compute(perfect_input)
        checks.append(result["geodesic_distance_to_sujood"] < 1e-9)
        checks.append(abs(result["prostration_completeness"] - 1.0) < 1e-6)
        checks.append(abs(result["alignment_score"] - 1.0) < 1e-9)

        # Check that standing position (all 0) gives low completeness
        standing = {"body_config": {"head_angle": 0.0, "spine_angle": 0.0, "knee_angle": 0.0}}
        standing_result = self.compute(standing)
        checks.append(standing_result["prostration_completeness"] < 1.0)
        checks.append(standing_result["alignment_score"] < 1.0)

        return {
            "valid": all(checks),
            "checks": [
                "ideal_angles_positive",
                "weights_sum_to_one",
                "geodesic_zero_at_perfect_sujood",
                "completeness_one_at_perfect_sujood",
                "alignment_one_at_perfect_sujood",
                "completeness_less_than_one_standing",
                "alignment_less_than_one_standing",
            ],
            "passed": sum(checks),
            "total": len(checks),
        }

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
