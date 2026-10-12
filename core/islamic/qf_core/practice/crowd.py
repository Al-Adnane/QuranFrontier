"""Hajj crowd flow — Greenshields fundamental diagram with safety bands.

PRACTICE. 2-3 million pilgrims move through fixed corridors (Jamarat,
Mataf, Mina). Crowd crushes at Mina (2015) killed over 2,000 people.
The LWR/Greenshields model is the standard engineering tool for
computing safe throughput and flagging dangerous densities.
"""
from typing import Dict

# Empirical thresholds from crowd-safety literature (Fruin, Still)
DENSITY_SAFE = 2.0        # persons/m^2 — free flow
DENSITY_CRITICAL = 4.0    # persons/m^2 — congested, stop-start waves
DENSITY_DANGEROUS = 6.0   # persons/m^2 — compressive asphyxia risk


class HajjCrowd:
    kind = "PRACTICE"
    source = "LWR/Greenshields flow model; Fruin crowd-safety thresholds"

    def compute(self, density: float, corridor_width_m: float,
                v_max: float = 1.3, rho_jam: float = 8.0) -> Dict:
        if density < 0 or corridor_width_m <= 0:
            raise ValueError("density must be >= 0, corridor width positive")
        if not 0 < v_max <= 3 or rho_jam <= 0:
            raise ValueError("v_max in (0,3] m/s and rho_jam positive")

        rho = min(density, rho_jam)
        v = v_max * (1 - rho / rho_jam)          # Greenshields
        q = rho * v                              # flow per metre width
        throughput = q * corridor_width_m        # persons/second
        rho_optimal = rho_jam / 2                # max-flow density
        q_max = rho_optimal * v_max * 0.5 * corridor_width_m

        if density < DENSITY_SAFE:
            status = "safe"
        elif density < DENSITY_CRITICAL:
            status = "congested"
        elif density < DENSITY_DANGEROUS:
            status = "critical"
        else:
            status = "dangerous_stop_entry"

        return {
            "density": density,
            "speed_ms": round(v, 3),
            "flow_per_m": round(q, 3),
            "throughput_per_s": round(throughput, 1),
            "throughput_per_hour": round(throughput * 3600),
            "optimal_density": rho_optimal,
            "max_throughput_per_s": round(q_max, 1),
            "status": status,
            "source": self.source,
        }

    def verify(self) -> bool:
        free = self.compute(1.0, 10.0)
        assert free["status"] == "safe"
        # Flow peaks at rho_jam/2, falls beyond it
        at_opt = self.compute(4.0, 10.0, rho_jam=8.0)
        beyond = self.compute(6.5, 10.0, rho_jam=8.0)
        assert at_opt["flow_per_m"] > beyond["flow_per_m"]
        crush = self.compute(7.0, 10.0)
        assert crush["status"] == "dangerous_stop_entry"
        return True
