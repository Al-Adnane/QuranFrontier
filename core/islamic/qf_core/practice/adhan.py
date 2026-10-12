"""Adhan acoustic coverage — how far the call to prayer carries.

PRACTICE. Mosques placing outdoor loudspeakers need the intelligible
radius: spherical spreading plus atmospheric absorption against an
ambient-noise floor. Standard outdoor acoustics, applied to a five-
times-daily need.
"""
import math
from typing import Dict


class AdhanCoverage:
    kind = "PRACTICE"
    source = "Spherical spreading + ISO 9613 atmospheric absorption"

    def compute(self, source_power_w: float, ambient_noise_db: float = 55.0,
                absorption_db_per_100m: float = 0.4) -> Dict:
        if source_power_w <= 0:
            raise ValueError("source power must be positive")
        if absorption_db_per_100m < 0:
            raise ValueError("absorption cannot be negative")

        # SPL at 1 m for an isotropic source: Lw - 11 dB
        lw = 10 * math.log10(source_power_w / 1e-12)
        spl_1m = lw - 11.0

        # Find r where SPL(r) drops to ambient + 5 dB (intelligibility margin)
        target = ambient_noise_db + 5.0
        lo, hi = 1.0, 20_000.0

        def spl(r: float) -> float:
            return spl_1m - 20 * math.log10(r) - absorption_db_per_100m * r / 100

        if spl(hi) > target:
            radius = hi
        elif spl(lo) < target:
            radius = 0.0
        else:
            for _ in range(60):
                mid = (lo + hi) / 2
                if spl(mid) > target:
                    lo = mid
                else:
                    hi = mid
            radius = (lo + hi) / 2

        return {
            "spl_at_1m_db": round(spl_1m, 1),
            "intelligible_radius_m": round(radius, 0),
            "coverage_area_km2": round(math.pi * radius ** 2 / 1e6, 3),
            "ambient_noise_db": ambient_noise_db,
            "source": self.source,
        }

    def verify(self) -> bool:
        quiet = self.compute(50.0, ambient_noise_db=45.0)   # rural night
        noisy = self.compute(50.0, ambient_noise_db=65.0)   # city day
        assert quiet["intelligible_radius_m"] > noisy["intelligible_radius_m"]
        bigger = self.compute(200.0, ambient_noise_db=65.0)
        assert bigger["intelligible_radius_m"] > noisy["intelligible_radius_m"]
        return True
