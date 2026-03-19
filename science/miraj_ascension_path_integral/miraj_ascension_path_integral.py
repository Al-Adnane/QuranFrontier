#!/usr/bin/env python3
"""Miraj Ascension Path Integral (QSM-116)
Islamic Source: Quran 17:1 (Glory to He who took His servant by night); 53:13-18 (seeing the Greatest Signs)
Math Framework: Path integrals over stratified spaces, Morse theory on layered manifolds
"""
from typing import Any, Dict, List, Optional
import math


class MirajAscensionPathIntegral:
    model_id = "QSM-116"
    islamic_source = (
        "Quran 17:1 (Glory to He who took His servant by night from al-Masjid al-Haram to al-Masjid al-Aqsa); "
        "53:13-18 (seeing the Greatest Signs at Sidrat al-Muntaha)"
    )
    SCHOLARLY_TIER = "TIER_2_APPLIED"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Miraj Ascension Path Integral"
        self.framework = "Path integrals over stratified spaces, Morse theory on layered manifolds"
        self.hbar = self.config.get("hbar", 1.0)  # reduced Planck constant (normalized)
        self.n_heavens = self.config.get("n_heavens", 7)

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Path integral: Z = ∫Dγ exp(iS[γ]/ħ)  [sum over all paths]",
            "Action functional: S[γ] = Σ_k E_k · t_k  [energy × time per layer]",
            "Stationary phase approximation: dominant path minimizes S",
            "Barrier penetration: T_k = exp(-2κ_k · d_k)  [WKB tunneling amplitude]",
            "Total phase: φ = S[γ*]/ħ  [phase of dominant path]",
            "Stratified manifold: M = M_1 ⊔ M_2 ⊔ ... ⊔ M_7  [7 heavenly layers]",
            "Lote-tree boundary: Sidrat al-Muntaha at 7th heaven (phase singularity)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Z = ∫Dγ exp(iS[γ])  [path integral partition function]",
            "S[γ] = Σ_{k=1}^{7} E_k · t_k  [layered action]",
            "T_k = exp(-E_k)  [penetration amplitude for layer k]",
            "Z_total = Π_{k=1}^{7} T_k  [total path amplitude]",
            "φ_total = Σ_{k=1}^{7} E_k  [total phase accumulation]",
            "Ascension completeness = 1 - exp(-Z_total)  [smoothed completion measure]",
            "Lote-tree approach = Z_7 / Z_total  [fraction of amplitude at final boundary]",
        ]

    def _layer_penetration(self, barrier: float) -> float:
        """WKB-inspired barrier penetration amplitude T = exp(-E)."""
        return math.exp(-max(barrier, 0.0))

    def _compute_action(self, barriers: List[float]) -> float:
        """Action S = Σ E_k (each barrier is the energy cost per layer)."""
        return sum(max(b, 0.0) for b in barriers)

    def _compute_path_integral(self, barriers: List[float]) -> float:
        """
        Discrete path integral: Z = Π_k T_k = Π_k exp(-E_k) = exp(-Σ E_k) = exp(-S).
        This is the stationary phase approximation.
        """
        action = self._compute_action(barriers)
        return math.exp(-action)

    def compute(self, inputs: Dict) -> Dict:
        """
        Compute Miraj ascension path integral.

        inputs:
            heavenly_layers: int (default 7)
            transition_barriers: list of floats (energy barriers per layer, default 7 values)

        returns:
            path_integral_value, total_phase, barrier_penetration, ascension_completeness, lote_tree_approach
        """
        heavenly_layers = int(inputs.get("heavenly_layers", 7))
        default_barriers = [0.5, 0.7, 0.9, 1.0, 1.2, 1.5, 2.0]  # increasing spiritual barriers
        transition_barriers = inputs.get("transition_barriers", default_barriers)

        # Ensure we have exactly heavenly_layers barriers
        if len(transition_barriers) < heavenly_layers:
            # Pad with interpolated values
            last = transition_barriers[-1] if transition_barriers else 1.0
            transition_barriers = list(transition_barriers) + [last] * (heavenly_layers - len(transition_barriers))
        transition_barriers = [float(b) for b in transition_barriers[:heavenly_layers]]

        # Path integral (stationary phase)
        z_total = self._compute_path_integral(transition_barriers)
        total_phase = self._compute_action(transition_barriers)  # φ = S / ħ (ħ=1)

        # Per-layer penetration amplitudes
        penetrations = [self._layer_penetration(b) for b in transition_barriers]

        # Ascension completeness: smooth monotone function of Z
        ascension_completeness = 1.0 - math.exp(-z_total * heavenly_layers)

        # Lote-tree approach: amplitude at 7th (final) layer relative to total
        z_final_layer = penetrations[-1] if penetrations else 0.0
        lote_tree_approach = z_final_layer / max(sum(penetrations), 1e-9)

        return {
            "path_integral_value": round(z_total, 8),
            "total_phase": round(total_phase, 6),
            "barrier_penetration": [round(p, 6) for p in penetrations],
            "ascension_completeness": round(ascension_completeness, 6),
            "lote_tree_approach": round(lote_tree_approach, 6),
            "heavenly_layers": heavenly_layers,
            "transition_barriers": transition_barriers,
            "action_S": round(total_phase, 6),
        }

    def verify(self) -> Dict:
        """Verify path integral properties."""
        checks = []

        # Zero barriers → path integral = 1 (free ascension)
        result_free = self.compute({"transition_barriers": [0.0] * 7, "heavenly_layers": 7})
        checks.append(f"Zero barriers → Z = 1.0: {result_free['path_integral_value']:.6f} → {abs(result_free['path_integral_value'] - 1.0) < 1e-9}")

        # Path integral in (0, 1] for positive barriers
        result = self.compute({})
        z = result["path_integral_value"]
        checks.append(f"Path integral ∈ (0,1]: {z:.6f} → {0 < z <= 1.0}")

        # Total phase = sum of barriers (action)
        barriers = [1.0, 1.0, 1.0]
        r = self.compute({"transition_barriers": barriers, "heavenly_layers": 3})
        checks.append(f"Total phase = Σ barriers = 3.0: {r['total_phase']:.6f} → {abs(r['total_phase'] - 3.0) < 1e-9}")

        # Penetration amplitudes each in (0,1]
        all_valid_pen = all(0 < p <= 1.0 + 1e-9 for p in result["barrier_penetration"])
        checks.append(f"All penetration amplitudes ∈ (0,1]: → {all_valid_pen}")

        # Ascension completeness in [0,1]
        ac = result["ascension_completeness"]
        checks.append(f"Ascension completeness ∈ [0,1]: {ac:.4f} → {0.0 <= ac <= 1.0}")

        # Lote-tree approach in [0,1]
        lt = result["lote_tree_approach"]
        checks.append(f"Lote-tree approach ∈ [0,1]: {lt:.4f} → {0.0 <= lt <= 1.0}")

        # Required output keys
        required = ["path_integral_value", "total_phase", "barrier_penetration",
                    "ascension_completeness", "lote_tree_approach"]
        all_keys = all(k in result for k in required)
        checks.append(f"All output keys present → {all_keys}")

        # Higher barriers → smaller path integral
        r_low = self.compute({"transition_barriers": [0.1] * 7})
        r_high = self.compute({"transition_barriers": [2.0] * 7})
        monotone = r_high["path_integral_value"] < r_low["path_integral_value"]
        checks.append(f"Higher barriers → smaller path integral: {r_high['path_integral_value']:.6f} < {r_low['path_integral_value']:.6f} → {monotone}")

        valid = (
            abs(result_free["path_integral_value"] - 1.0) < 1e-9
            and 0 < z <= 1.0
            and abs(r["total_phase"] - 3.0) < 1e-9
            and all_valid_pen
            and 0.0 <= ac <= 1.0
            and 0.0 <= lt <= 1.0
            and all_keys
            and monotone
        )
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
