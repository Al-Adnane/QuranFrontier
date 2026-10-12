"""Halocline barrier — stability of seawater density interfaces.

VERIFY. Quran 55:19-20 describes two seas meeting with a persistent
barrier between them (halocline: Mediterranean-Atlantic, Baltic-North
Sea). Richardson number (Ri) predicts when turbulent mixing is suppressed
and a boundary persists — a testable claim about the ocean.
"""
from typing import Dict


class HaloclineBarrier:
    kind = "VERIFY"
    source = "Quran 55:19-20; Richardson number fluid stability criterion"

    @staticmethod
    def _density(salinity_psu: float) -> float:
        # Simplified: ρ ≈ 1000 + 0.8 × S  kg/m³
        return 1000 + 0.8 * salinity_psu

    def compute(self, salinity_1_psu: float, salinity_2_psu: float,
                interface_thickness_m: float = 10.0,
                shear_velocity_m_s: float = 0.1) -> Dict:
        if interface_thickness_m <= 0 or shear_velocity_m_s < 0:
            raise ValueError("thickness positive, velocity non-negative")

        rho1 = self._density(salinity_1_psu)
        rho2 = self._density(salinity_2_psu)
        drho = abs(rho2 - rho1)
        rho_avg = (rho1 + rho2) / 2

        g = 9.81
        ri = (g * drho * interface_thickness_m) / (rho_avg * (shear_velocity_m_s ** 2)) \
            if shear_velocity_m_s > 0 else float('inf')

        # Ri > 0.25 suppresses turbulent mixing (barrier persists)
        stable = ri > 0.25
        return {
            "salinity_1_psu": salinity_1_psu,
            "salinity_2_psu": salinity_2_psu,
            "density_difference_kg_m3": round(drho, 1),
            "richardson_number": round(ri, 3),
            "barrier_stable": stable,
            "source": self.source,
        }

    def verify(self) -> bool:
        # Mediterranean (S≈38.5) meets Atlantic (S≈35)
        med_atl = self.compute(38.5, 35.0)
        assert med_atl["barrier_stable"] and med_atl["richardson_number"] > 0.25
        # No salinity difference => no barrier
        none = self.compute(35.0, 35.0)
        assert not none["barrier_stable"]
        return True
