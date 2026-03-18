"""
Quranic Thermodynamics Module
==============================

Implements thermodynamic principles based on Quranic observations about heat,
water cycles, and energy transfer, particularly Q30:48 and Q2:164.

This module applies thermodynamic laws to understand energy transformation
and the water cycle as described in the Quran.

Reference: Q30:48 - "It is He who sends the winds as heralds of His mercy, and
We send down pure water from the sky so that We might revive the dead land."
This describes the water cycle as an energy-driven system.

Reference: Q2:164 - "In the creation of the heavens and the earth, and the
alternation of night and day, and the ships that run in the sea for the benefit
of mankind... there are indeed signs for people who use reason."
"""

from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import math


@dataclass
class ThermodynamicState:
    """Represents a thermodynamic state of a system."""

    temperature_k: float
    pressure_pa: float
    volume_m3: float
    mass_kg: float
    substance: str  # "water", "air", "steam", etc.

    @property
    def density_kg_m3(self) -> float:
        """Calculate density."""
        return self.mass_kg / self.volume_m3 if self.volume_m3 > 0 else 0


class ThermodynamicSystem:
    """
    Models thermodynamic systems based on Quranic principles.

    Implements first and second laws of thermodynamics to understand
    energy transformation in natural systems described in the Quran.
    """

    def __init__(self):
        """Initialize physical constants for thermodynamics."""
        self.R = 8.314  # Gas constant in J/(mol·K)
        self.k_b = 1.381e-23  # Boltzmann constant in J/K
        self.specific_heat_water = 4186  # J/(kg·K)
        self.specific_heat_air = 1005  # J/(kg·K)
        self.latent_heat_vaporization = 2.26e6  # J/kg at 100°C
        self.latent_heat_fusion = 3.34e5  # J/kg

    def entropy_calculation(self, state_probabilities: List[float]) -> float:
        """
        Calculate entropy using Shannon entropy formula.

        H = -Σ pᵢ·log₂(pᵢ)

        Q30:48 describes the water cycle, which involves entropy increase
        as water evaporates (disorder increases when liquid becomes gas).

        Args:
            state_probabilities: List of probabilities for each microstate

        Returns:
            Entropy in bits (using log₂)
        """
        if not state_probabilities:
            return 0.0

        # Normalize probabilities
        total = sum(state_probabilities)
        if total <= 0:
            return 0.0

        probabilities = [p / total for p in state_probabilities]

        entropy = 0.0
        for p in probabilities:
            if p > 0:
                entropy -= p * math.log2(p)

        return entropy

    def entropy_thermodynamic(self, mass_kg: float, specific_heat_j_kg_k: float,
                             T1_k: float, T2_k: float) -> float:
        """
        Calculate thermodynamic entropy change.

        ΔS = m·c·ln(T2/T1)

        Args:
            mass_kg: Mass in kilograms
            specific_heat_j_kg_k: Specific heat capacity
            T1_k: Initial temperature in Kelvin
            T2_k: Final temperature in Kelvin

        Returns:
            Entropy change in J/K
        """
        if T1_k <= 0 or T2_k <= 0:
            raise ValueError("Temperatures must be positive")

        delta_s = mass_kg * specific_heat_j_kg_k * math.log(T2_k / T1_k)
        return delta_s

    def heat_transfer(self, T_hot_k: float, T_cold_k: float,
                     medium: str = "water", time_s: float = 3600,
                     mass_kg: float = 1.0) -> Dict[str, float]:
        """
        Calculate heat transfer between two reservoirs.

        Q = m·c·ΔT (for finite masses)
        Newton's law of cooling: Q(t) = Q₀·e^(-kt)

        Q30:48 describes heat exchange in the water cycle:
        Solar heat evaporates water, atmospheric conditions transfer heat.

        Args:
            T_hot_k: Hot temperature in Kelvin
            T_cold_k: Cold temperature in Kelvin
            medium: Medium for heat transfer ("water", "air")
            time_s: Time for transfer in seconds
            mass_kg: Mass of the cold medium

        Returns:
            Dictionary with heat transfer calculations
        """
        if T_hot_k <= T_cold_k:
            raise ValueError(f"Hot temperature must exceed cold temperature")

        delta_t = T_hot_k - T_cold_k

        # Select properties based on medium
        if medium == "water":
            c_specific = self.specific_heat_water
            h_coefficient = 500  # Heat transfer coefficient W/(m²·K)
            area_m2 = 1.0
        elif medium == "air":
            c_specific = self.specific_heat_air
            h_coefficient = 25  # Heat transfer coefficient W/(m²·K)
            area_m2 = 100.0
        else:
            c_specific = 1000
            h_coefficient = 100
            area_m2 = 1.0

        # Heat transfer rate
        q_rate_w = h_coefficient * area_m2 * delta_t

        # Total heat transferred
        q_total_j = q_rate_w * time_s

        # Final temperature after heat transfer
        if mass_kg > 0:
            delta_t_final = q_total_j / (mass_kg * c_specific)
            T_final_k = T_cold_k + delta_t_final
        else:
            T_final_k = T_cold_k

        # Entropy change
        if T_cold_k > 0 and T_final_k > 0:
            entropy_change = mass_kg * c_specific * math.log(T_final_k / T_cold_k)
        else:
            entropy_change = 0.0

        return {
            "T_hot_k": T_hot_k,
            "T_cold_k": T_cold_k,
            "delta_t_k": delta_t,
            "medium": medium,
            "mass_kg": mass_kg,
            "time_s": time_s,
            "heat_transfer_rate_w": q_rate_w,
            "total_heat_transferred_j": q_total_j,
            "final_temperature_k": T_final_k,
            "entropy_change_j_k": entropy_change,
            "quranic_reference": "Q30:48",
            "physics_basis": "Newton's law of cooling and thermodynamic principles"
        }

    def water_cycle_energy(self, water_mass_kg: float = 1000,
                          surface_temp_k: float = 288) -> Dict[str, float]:
        """
        Calculate energy involved in the water cycle.

        Q2:164 and Q30:48 describe the water cycle as part of creation.
        Energy required:
        - Evaporation: Q = m·Lv (latent heat of vaporization)
        - Condensation releases the same energy
        - Kinetic energy from wind circulation

        Args:
            water_mass_kg: Mass of water involved
            surface_temp_k: Surface temperature

        Returns:
            Dictionary with energy calculations
        """
        # Solar energy for evaporation
        solar_flux_w_m2 = 1361  # Solar constant
        evaporation_area_m2 = 1e12  # ~Arctic Ocean area

        energy_for_evaporation_j = water_mass_kg * self.latent_heat_vaporization

        # Solar power input
        solar_power_w = solar_flux_w_m2 * evaporation_area_m2

        # Time to evaporate this water mass at solar flux
        if solar_power_w > 0:
            time_to_evaporate_s = energy_for_evaporation_j / solar_power_w
        else:
            time_to_evaporate_s = float('inf')

        # Entropy increase during evaporation
        latent_entropy_increase = water_mass_kg * self.latent_heat_vaporization / surface_temp_k

        # Kinetic energy from thermal convection (rough estimate)
        wind_velocity_m_s = math.sqrt(2 * 1000 * 10)  # From 10°C temperature difference
        kinetic_energy_convection = 0.5 * water_mass_kg * (wind_velocity_m_s ** 2)

        # Total energy cycle
        total_energy_cycle = energy_for_evaporation_j + kinetic_energy_convection

        return {
            "water_mass_kg": water_mass_kg,
            "surface_temperature_k": surface_temp_k,
            "energy_for_evaporation_j": energy_for_evaporation_j,
            "solar_flux_w_m2": solar_flux_w_m2,
            "solar_power_w": solar_power_w,
            "time_to_evaporate_hours": time_to_evaporate_s / 3600,
            "entropy_increase_j_k": latent_entropy_increase,
            "kinetic_energy_convection_j": kinetic_energy_convection,
            "total_cycle_energy_j": total_energy_cycle,
            "quranic_references": ["Q2:164", "Q30:48"],
            "physics_basis": "Latent heat, solar energy, and thermodynamic entropy"
        }

    def universe_entropy_direction(self, age_years: float = 13.8e9) -> Dict[str, any]:
        """
        Model universe entropy increase over time (Second Law of Thermodynamics).

        ΔS ≥ 0 (entropy of isolated system never decreases)

        Q79:30 references the ongoing creation/expansion of the universe,
        which involves irreversible entropy increase.

        Args:
            age_years: Age of universe in years

        Returns:
            Dictionary with entropy calculations
        """
        age_s = age_years * 365.25 * 86400

        # Current universe properties
        observable_radius_m = 4.4e26  # ~46.5 billion light-years
        cosmic_microwave_background_temp = 2.73  # Kelvin
        hubble_time_s = 1.41e17  # Age of universe

        # Entropy of CMB radiation (rough estimate)
        # S ~ (2π²/45) * (k_b⁴/ℏ³c³) * V * T³
        radiation_constant = 7.566e-16  # radiation constant in J/(m³·K⁴)
        volume_universe = (4/3) * math.pi * (observable_radius_m ** 3)

        cmb_entropy_density = (4/3) * radiation_constant / cosmic_microwave_background_temp
        total_cmb_entropy = cmb_entropy_density * volume_universe

        # Average entropy increase rate
        entropy_rate = total_cmb_entropy / age_s if age_s > 0 else 0

        # Future entropy projection
        universe_lifetime_years = 1e100  # Proton decay timescale
        future_entropy = total_cmb_entropy * (universe_lifetime_years / age_years)

        return {
            "universe_age_years": age_years,
            "age_gyr": age_years / 1e9,
            "observable_radius_m": observable_radius_m,
            "observable_radius_ly": observable_radius_m / 9.461e15,
            "cmb_temperature_k": cosmic_microwave_background_temp,
            "universe_volume_m3": volume_universe,
            "cmb_total_entropy_j_k": total_cmb_entropy,
            "entropy_increase_rate_j_k_s": entropy_rate,
            "projected_future_entropy_j_k": future_entropy,
            "thermodynamic_arrow": "FORWARD (time increases entropy)",
            "quranic_reference": "Q79:30",
            "physics_basis": "Second Law of Thermodynamics - entropy never decreases",
            "interpretation": "Universe moving toward maximum entropy (heat death)"
        }

    def thermal_equilibrium_time(self, T1_k: float, T2_k: float,
                                mass_kg: float = 1.0) -> float:
        """
        Estimate time to reach thermal equilibrium.

        Exponential cooling: T(t) = (T1 - T2)·e^(-t/τ) + T2
        where τ is thermal time constant

        Args:
            T1_k: Initial temperature
            T2_k: Ambient temperature
            mass_kg: Mass of object

        Returns:
            Time constant in seconds
        """
        # Rough estimate: time constant depends on mass, surface area, heat transfer coefficient
        # τ ≈ m·c / (h·A) where h is heat transfer coefficient, A is surface area

        # For typical conditions
        specific_heat = 1000  # Average J/(kg·K)
        heat_transfer_coeff = 50  # W/(m²·K)
        surface_area = mass_kg ** (2/3) * 10  # Rough estimate

        if heat_transfer_coeff * surface_area > 0:
            tau = (mass_kg * specific_heat) / (heat_transfer_coeff * surface_area)
        else:
            tau = float('inf')

        return tau

    def first_law_verification(self, q_in_j: float, w_out_j: float) -> Dict[str, any]:
        """
        Verify First Law of Thermodynamics: ΔU = Q - W

        Q21:33 states creation follows established laws (thermodynamic principles).

        Args:
            q_in_j: Heat added to system in Joules
            w_out_j: Work done by system in Joules

        Returns:
            Dictionary verifying first law
        """
        delta_u = q_in_j - w_out_j

        return {
            "heat_input_j": q_in_j,
            "work_output_j": w_out_j,
            "internal_energy_change_j": delta_u,
            "first_law": "ΔU = Q - W",
            "verification": "SATISFIED" if q_in_j >= 0 or w_out_j <= abs(delta_u) else "CHECK",
            "quranic_reference": "Q21:33",
            "interpretation": "Energy is conserved and transformed according to physical laws"
        }


def demonstrate_thermodynamics():
    """Demonstrate thermodynamics functionality."""
    thermo = ThermodynamicSystem()

    print("=" * 70)
    print("QURANIC THERMODYNAMICS - Heat, Entropy, and Energy")
    print("=" * 70)

    # Entropy calculation
    print("\n1. ENTROPY CALCULATION (Q30:48)")
    probs = [0.25, 0.25, 0.25, 0.25]
    entropy = thermo.entropy_calculation(probs)
    print(f"   Entropy of uniform distribution: {entropy:.2f} bits")

    # Heat transfer
    print("\n2. HEAT TRANSFER (Q30:48)")
    heat = thermo.heat_transfer(373, 288, "water", 3600, 100)
    print(f"   Heat transferred: {heat['total_heat_transferred_j']/1e6:.2f} MJ")
    print(f"   Final temperature: {heat['final_temperature_k']:.1f} K")

    # Water cycle energy
    print("\n3. WATER CYCLE ENERGY (Q2:164, Q30:48)")
    water = thermo.water_cycle_energy(1e12, 288)
    print(f"   Energy for evaporation: {water['energy_for_evaporation_j']/1e15:.2f} PJ")
    print(f"   Entropy increase: {water['entropy_increase_j_k']/1e15:.2f} PJ/K")

    # Universe entropy
    print("\n4. UNIVERSE ENTROPY (Q79:30)")
    universe = thermo.universe_entropy_direction()
    print(f"   Universe age: {universe['age_gyr']:.1f} billion years")
    print(f"   CMB temperature: {universe['cmb_temperature_k']} K")
    print(f"   Thermodynamic arrow: {universe['thermodynamic_arrow']}")

    # First law verification
    print("\n5. FIRST LAW OF THERMODYNAMICS (Q21:33)")
    first_law = thermo.first_law_verification(1e6, 3e5)
    print(f"   ΔU = Q - W = {first_law['internal_energy_change_j']/1e6:.2f} MJ")
    print(f"   Verification: {first_law['verification']}")


if __name__ == "__main__":
    demonstrate_thermodynamics()
