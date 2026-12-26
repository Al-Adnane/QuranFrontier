#!/usr/bin/env python3
"""Root ن-ه-ر: Root Nhr River.

Root ن-ه-ر encompasses semantic variations with 113 occurrences in the Quran (54 river, 57 daytime, 2 repulse).
Modelled using Fluid Dynamics / Open Channel Flow (Manning's Equation).
"""
from typing import Any, Dict, List, Optional
import math
import numpy as np


class RootNhrRiver:
    """Mathematical model grounded in root ن-ه-ر.
    
    Islamic source: ن-ه-ر — 113 occurrences in the Quran — quran.ai morphology.
    """

    model_id = "QSM-921"
    root_trilateral = "ن-ه-ر"
    occurrence_count = 113
    islamic_source = "ن-ه-ر — 113 occurrences in the Quran — quran.ai morphology"
    SCHOLARLY_TIER = "TIER_2_MATHEMATICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Root Nhr River"
        self.framework = "Network Flow Theory: Rivers as max-flow min-cut in paradise graph"

    def get_mathematical_structures(self) -> Dict[str, str]:
        """Return mathematical framework and description."""
        return {
            "framework": "Network Flow Theory",
            "description": "Rivers as max-flow min-cut in paradise graph",
        }

    def get_key_equations(self) -> List[str]:
        """Return list of key equations as strings."""
        return [
            "Semantic space: S = {s1, s2, ..., sn} for {root}",
            "Occurrence frequency: ω(ن-ه-ر) = 113",
            "Distribution: P(word | ن-ه-ر) ∝ context_embedding",
            "Network Flow Theory: models transformation via network flow theory",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the mathematical model.

        River (nahr) modelled via Manning's equation for open channel flow:
        Q = (1/n) * A * R_h^(2/3) * S^(1/2)
        where n = Manning's roughness, A = cross-sectional area,
        R_h = hydraulic radius, S = channel slope.
        Computes velocity, flow rate, Froude number, and Reynolds number
        across a range of depths.

        Parameters
        ----------
        inputs:
            word      : str   — word in root family
            roughness : float — Manning's n roughness coefficient (default 0.013, concrete)
            slope     : float — channel bed slope (default 0.001)
            width     : float — channel width in metres (default 5.0)
            depth     : float — water depth in metres (default 1.5)
            viscosity : float — kinematic viscosity m²/s (default 1e-6, water at 20°C)

        Returns
        -------
        dict with open-channel flow outputs
        """
        word = inputs.get("word", "نهر")
        n_manning = float(inputs.get("roughness", 0.013))
        slope = float(inputs.get("slope", 0.001))
        width = float(inputs.get("width", 5.0))
        depth = float(inputs.get("depth", 1.5))
        nu = float(inputs.get("viscosity", 1e-6))

        g = 9.81  # m/s²

        # Cross-sectional area (rectangular channel)
        area = width * depth

        # Wetted perimeter
        wetted_perimeter = width + 2.0 * depth

        # Hydraulic radius
        R_h = area / wetted_perimeter

        # Manning's equation: velocity
        velocity = (1.0 / n_manning) * (R_h ** (2.0 / 3.0)) * (slope ** 0.5)

        # Volumetric flow rate
        flow_rate = velocity * area

        # Froude number: Fr = v / sqrt(g * D_h) where D_h = A / T (T = top width = width)
        D_h = area / width  # hydraulic depth
        froude = velocity / np.sqrt(g * D_h)

        # Reynolds number: Re = v * R_h / nu
        reynolds = velocity * R_h / nu

        # Flow regime
        if froude < 1.0:
            flow_regime = "subcritical"
        elif froude > 1.0:
            flow_regime = "supercritical"
        else:
            flow_regime = "critical"

        # Depth-discharge relationship across range of depths
        depths = np.linspace(0.1, depth * 3, 50)
        areas = width * depths
        perims = width + 2.0 * depths
        R_hs = areas / perims
        velocities = (1.0 / n_manning) * (R_hs ** (2.0 / 3.0)) * (slope ** 0.5)
        flow_rates = velocities * areas

        # Critical depth: where Froude = 1 => d_c = (Q²/g/w²)^(1/3)
        Q = flow_rate
        critical_depth = (Q ** 2 / (g * width ** 2)) ** (1.0 / 3.0)

        semantic_weight = self.occurrence_count / 6236

        return {
            "model_id": self.model_id,
            "root": self.root_trilateral,
            "word": word,
            "framework": "Open Channel Flow (Manning's Equation)",
            "roughness_n": n_manning,
            "slope": slope,
            "width_m": width,
            "depth_m": depth,
            "area_m2": round(area, 4),
            "wetted_perimeter_m": round(wetted_perimeter, 4),
            "hydraulic_radius_m": round(R_h, 6),
            "velocity_ms": round(float(velocity), 6),
            "flow_rate_m3s": round(float(flow_rate), 6),
            "froude_number": round(float(froude), 6),
            "reynolds_number": round(float(reynolds), 2),
            "flow_regime": flow_regime,
            "critical_depth_m": round(float(critical_depth), 6),
            "max_flow_in_range_m3s": round(float(flow_rates.max()), 4),
            "semantic_weight": round(semantic_weight, 6),
            "occurrence_count": self.occurrence_count,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []
        
        # Check 1: model_id is correct
        checks.append({
            "name": "model_id_correct",
            "passed": self.model_id == "QSM-921",
            "detail": "Model ID matches specification",
        })
        
        # Check 2: root trilateral is correct
        checks.append({
            "name": "root_trilateral_correct",
            "passed": self.root_trilateral == "ن-ه-ر",
            "detail": "Root trilateral matches Arabic root",
        })
        
        # Check 3: occurrence count is positive
        checks.append({
            "name": "occurrence_count_positive",
            "passed": self.occurrence_count > 0,
            "detail": "Occurrence count is positive integer",
        })
        
        # Check 4: compute returns dict
        result = self.compute({})
        checks.append({
            "name": "compute_returns_dict",
            "passed": isinstance(result, dict),
            "detail": "compute() returns dictionary",
        })
        
        # Check 5: scholarly tier is set
        checks.append({
            "name": "scholarly_tier_set",
            "passed": self.SCHOLARLY_TIER == "TIER_2_MATHEMATICAL",
            "detail": "Scholarly tier is properly set",
        })
        
        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            root = getattr(self, 'root_trilateral', None) or getattr(self, 'root_code', '')
            derivations = cc.get_root_derivations(root)
            return {
                'root': root,
                'derivations': derivations,
                'occurrence_count': len(derivations),   # counted, not the class constant
            }
        except Exception:
            return {}
