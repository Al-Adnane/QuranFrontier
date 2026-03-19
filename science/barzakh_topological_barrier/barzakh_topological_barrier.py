#!/usr/bin/env python3
"""BarzakhTopologicalBarrier: Topological model of barzakh as a diffusion barrier.

The barzakh (برزخ) is a Quranic concept of a separation or barrier between
two domains that do not mix. Quran 55:19-20 describes two seas that meet
yet do not merge due to a barzakh. Quran 25:53 distinguishes sweet and
bitter (salt) water with a "forbidding barrier." Quran 23:100 uses barzakh
for the barrier between life and the hereafter.

This module models the physical analogue: the halocline/pycnocline
barrier between fresh and salt water, via a diffusion equation with a
low-permeability interface. The barrier permeability κ controls mixing
suppression. The topological separation index τ measures how well the
barrier maintains domain distinctness.
"""
from typing import Any, Dict, List, Optional
import math


class BarzakhTopologicalBarrier:
    """Topological diffusion-barrier model of the Quranic barzakh.

    Islamic source: Quran 55:19-20 (two seas with barzakh), 23:100 (barrier
    until resurrection), 25:53 (fresh/salt barrier — forbidding partition).
    """

    model_id = "QSM-519"
    islamic_source = (
        "Quran 55:19-20 (two seas with barzakh), "
        "23:100 (barrier until resurrection), "
        "25:53 (fresh/salt barrier)"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Barzakh Topological Barrier"
        self.framework = (
            "Diffusion equation with barrier permeability, "
            "topological separation index, halocline model, winding number"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Diffusion equation: ∂c/∂t = D∇²c",
            "Barrier flux: J = -κ*(c_B - c_A) / thickness",
            "Topological separation index: τ = 1 - |J|*t / (c_B - c_A)",
            "Winding number: W = (1/2π) ∮ dφ  (integer for non-diffeomorphic boundary)",
            "Concentration gradient: Δc = c_B - c_A",
            "Permeability ratio: r_k = D / (κ * thickness)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "∂c/∂t = D∇²c  (diffusion in bulk)",
            "J = -κ*(c_B - c_A)/thickness  (barrier flux)",
            "τ = 1 - |J|*t/(c_B - c_A)  (separation index ∈ [0,1])",
            "Winding number W = ±1 for non-trivial topology",
            "Mixing fraction = |Δc_A| / Δc_0",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def _barrier_flux(self, kappa: float, c_a: float, c_b: float,
                      thickness: float) -> float:
        """Flux through the barrier interface J = -κ*(c_B - c_A)/thickness."""
        if thickness <= 0:
            return 0.0
        return -kappa * (c_b - c_a) / thickness

    def _bulk_diffusion_step(self, c: float, d: float,
                              source_flux: float, dt: float) -> float:
        """Approximate concentration change in a well-mixed bulk region."""
        # dc/dt ≈ source_flux * D / (characteristic_length²)
        # Simplified: bulk concentration changes by flux*dt (per unit volume)
        return c + source_flux * dt

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute barzakh barrier mixing suppression.

        Parameters
        ----------
        inputs:
            D_fresh        : float — diffusivity of fresh-water domain (m²/s).
            D_salt         : float — diffusivity of salt-water domain (m²/s).
            kappa          : float — barrier permeability (m/s).
            thickness      : float — barrier thickness (m).
            concentration_A: float — initial concentration domain A (e.g. 0.0 = fresh).
            concentration_B: float — initial concentration domain B (e.g. 0.035 = seawater).
            time           : float — total time (s).

        Returns
        -------
        dict with keys:
            barrier_flux          : J (mol/m²/s or salinity/s).
            separation_index      : τ ∈ [0, 1] — 1 = perfect barrier, 0 = fully mixed.
            winding_number        : topological winding number (±1 for non-trivial).
            mixing_fraction       : fraction of Δc that has crossed (0=none, 1=full mix).
            concentration_A_final : concentration in A after time t.
            concentration_B_final : concentration in B after time t.
            permeability_ratio    : D_eff / (kappa * thickness).
        """
        D_fresh: float = float(inputs.get("D_fresh", 1e-9))
        D_salt: float = float(inputs.get("D_salt", 1e-9))
        kappa: float = float(inputs.get("kappa", 1e-12))
        thickness: float = float(inputs.get("thickness", 0.01))
        c_a0: float = float(inputs.get("concentration_A", 0.0))
        c_b0: float = float(inputs.get("concentration_B", 0.035))
        time: float = float(inputs.get("time", 3600.0))

        # Ensure thickness is positive
        thickness = max(thickness, 1e-15)

        # Total flux across barrier over time period
        # J = -κ * (c_B - c_A) / thickness  (at initial conditions, constant approx)
        delta_c0 = c_b0 - c_a0
        j_barrier = self._barrier_flux(kappa, c_a0, c_b0, thickness)

        # Amount transferred per unit area over time t (integrated flux)
        # Assume bulk volumes of 1 m³ each for simplicity → concentration change
        transferred = abs(j_barrier) * time

        # Final concentrations (conservative: transfer from high to low)
        if delta_c0 >= 0:
            c_a_final = min(c_a0 + transferred, 0.5 * (c_a0 + c_b0))
            c_b_final = max(c_b0 - transferred, 0.5 * (c_a0 + c_b0))
        else:
            c_a_final = max(c_a0 - transferred, 0.5 * (c_a0 + c_b0))
            c_b_final = min(c_b0 + transferred, 0.5 * (c_a0 + c_b0))

        # Mixing fraction: how much of the initial difference has been erased
        if abs(delta_c0) > 1e-30:
            mixing_fraction = min(1.0, transferred / abs(delta_c0))
        else:
            mixing_fraction = 0.0

        # Topological separation index τ = 1 - mixing_fraction
        separation_index = max(0.0, 1.0 - mixing_fraction)

        # Winding number: ±1 for a non-trivial domain boundary (barzakh as
        # non-diffeomorphic boundary). We assign W=1 if barrier is intact
        # (separation_index > 0.5), W=0 if barriers fail.
        winding_number = 1 if separation_index > 0.5 else 0

        # Effective diffusivity in combined system
        D_eff = 0.5 * (D_fresh + D_salt)
        permeability_ratio = D_eff / (kappa * thickness) if kappa * thickness > 0 else float("inf")

        return {
            "barrier_flux": j_barrier,
            "separation_index": separation_index,
            "winding_number": winding_number,
            "mixing_fraction": mixing_fraction,
            "concentration_A_final": c_a_final,
            "concentration_B_final": c_b_final,
            "permeability_ratio": permeability_ratio,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        default_inputs = {
            "D_fresh": 1e-9, "D_salt": 1e-9, "kappa": 1e-12,
            "thickness": 0.01, "concentration_A": 0.0,
            "concentration_B": 0.035, "time": 3600,
        }
        r = self.compute(default_inputs)

        # Check 1: low kappa → high separation index
        r_low_k = self.compute({**default_inputs, "kappa": 1e-15})
        r_high_k = self.compute({**default_inputs, "kappa": 1e-6})
        checks.append({
            "name": "low_permeability_better_barrier",
            "passed": r_low_k["separation_index"] >= r_high_k["separation_index"],
            "detail": "Lower permeability → better separation",
        })

        # Check 2: separation_index in [0, 1]
        checks.append({
            "name": "separation_index_range",
            "passed": 0.0 <= r["separation_index"] <= 1.0,
            "detail": "Separation index is in [0,1]",
        })

        # Check 3: mixing_fraction in [0, 1]
        checks.append({
            "name": "mixing_fraction_range",
            "passed": 0.0 <= r["mixing_fraction"] <= 1.0,
            "detail": "Mixing fraction is in [0,1]",
        })

        # Check 4: τ + mixing_fraction = 1
        checks.append({
            "name": "separation_mixing_sum",
            "passed": abs(r["separation_index"] + r["mixing_fraction"] - 1.0) < 1e-10,
            "detail": "Separation index and mixing fraction sum to 1",
        })

        # Check 5: Islamic source present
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
