#!/usr/bin/env python3
"""SabSamawatLayers: Seven heavens as layered topological stratification.

The Quranic concept of sab' samawat (سبع سماوات) — seven heavens in layers
(tibaqan) — is formalised as a stratified topological space. Each layer has
distinct physical properties (density, energy), and the stratification index
measures how well-separated the layers are, analogous to geological or
atmospheric stratification.
"""
import math
from typing import Any, Dict, List, Optional


class SabSamawatLayers:
    """Stratified topological model of seven Quranic heavens.

    Islamic source: Quran 67:3 — 'He created seven heavens in layers
    (tibaqan). You see no inconsistency in the creation of the Most Merciful.'
    """

    model_id = "QSM-445"
    islamic_source = (
        "Quran 67:3 — 'He created seven heavens in layers (tibaqan)'"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    CANONICAL_LAYERS = 7

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sab Samawat Layers"
        self.framework = "Layered topological space, stratification theory"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Stratified space: X = X_1 ⊃ X_2 ⊃ ... ⊃ X_n (nested layers)",
            "Layer density: ρ_i ∈ ℝ⁺ — property of i-th layer",
            "Stratification index: σ = Σ|ρ_{i+1} - ρ_i| / n",
            "Interface tension: τ_i = |ρ_{i+1} - ρ_i|",
            "Samawat score: s = tanh(σ / mean(ρ))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "stratification = Σ |ρ_{i+1} - ρ_i| / n",
            "τ_i = |ρ_{i+1} - ρ_i|  (interface tension between layers)",
            "mean_density = (1/n) Σ ρ_i",
            "normalised_stratification = stratification / (mean_density + ε)",
            "samawat_score = tanh(normalised_stratification)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute stratification of layered heavens.

        Parameters
        ----------
        inputs:
            n_layers         : int — number of layers (default 7)
            layer_properties : list of float — density/property per layer

        Returns
        -------
        dict with keys:
            layer_densities      : list of float
            stratification_index : float
            interface_tensions   : list of float
            samawat_score        : float
        """
        n_layers: int = int(inputs.get("n_layers", self.CANONICAL_LAYERS))
        n_layers = max(2, n_layers)
        layer_properties: List[float] = [float(x) for x in inputs.get(
            "layer_properties",
            [1.0 / (i + 1) for i in range(n_layers)]
        )]

        # Pad or truncate to n_layers
        while len(layer_properties) < n_layers:
            layer_properties.append(layer_properties[-1] * 0.5)
        layer_properties = layer_properties[:n_layers]

        # Ensure all positive
        layer_densities = [max(1e-9, rho) for rho in layer_properties]

        # Interface tensions between adjacent layers
        interface_tensions = [
            abs(layer_densities[i + 1] - layer_densities[i])
            for i in range(n_layers - 1)
        ]

        # Stratification index
        stratification_index = sum(interface_tensions) / n_layers

        # Samawat score
        mean_density = sum(layer_densities) / n_layers
        norm_strat = stratification_index / (mean_density + 1e-12)
        samawat_score = math.tanh(norm_strat)

        return {
            "layer_densities": layer_densities,
            "stratification_index": stratification_index,
            "interface_tensions": interface_tensions,
            "samawat_score": samawat_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: 7 canonical layers
        r1 = self.compute({"n_layers": 7})
        checks.append({
            "name": "seven_layers",
            "passed": len(r1["layer_densities"]) == 7,
            "detail": "Canonical 7 heavens produce 7 layer densities",
        })

        # Check 2: uniform layers → low stratification
        r2 = self.compute({
            "n_layers": 7,
            "layer_properties": [1.0] * 7,
        })
        checks.append({
            "name": "uniform_low_stratification",
            "passed": r2["stratification_index"] < 1e-9,
            "detail": "Uniform layers yield zero stratification",
        })

        # Check 3: samawat_score in [0, 1]
        checks.append({
            "name": "score_range",
            "passed": 0.0 <= r1["samawat_score"] <= 1.0,
            "detail": "Samawat score is in valid range",
        })

        # Check 4: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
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
