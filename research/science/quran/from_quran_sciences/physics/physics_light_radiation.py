"""
Quranic Light and Electromagnetic Radiation Module
===================================================

Implements electromagnetic radiation principles based on Quranic light metaphors,
particularly Q24:35 which uses light as an analogy for divine guidance.

This module models light physics and explores connections between
physical light properties and Quranic guidance metaphors.

Reference: Q24:35 - "Allah is the Light of the heavens and the earth. The example
of His light is like a niche within which is a lamp; the lamp is within glass,
the glass as if it were a pearlescent [star] lit from [the oil of] a blessed olive
tree... Light upon light. Allah guides to His light whom He wills."
"""

from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import math


@dataclass
class ElectromagneticWave:
    """Represents an electromagnetic wave with properties."""

    frequency_hz: float
    wavelength_m: float
    intensity_w_m2: float
    polarization: str  # "linear", "circular", "unpolarized"
    medium: str = "vacuum"

    @property
    def speed_m_s(self) -> float:
        """Calculate wave speed (c in vacuum, less in media)."""
        if self.medium == "vacuum":
            return 3e8
        elif self.medium == "water":
            return 2.25e8
        elif self.medium == "glass":
            return 2e8
        else:
            return 2.5e8

    @property
    def energy_j(self) -> float:
        """Calculate photon energy E = hf."""
        h = 6.626e-34  # Planck's constant
        return h * self.frequency_hz


class ElectromagneticRadiation:
    """
    Models electromagnetic radiation based on Quranic principles.

    Implements light physics and explores metaphorical connections
    between physical light and divine guidance.
    """

    def __init__(self):
        """Initialize electromagnetic constants."""
        self.c = 3e8  # Speed of light in vacuum (m/s)
        self.h = 6.626e-34  # Planck's constant (J·s)
        self.k_b = 1.381e-23  # Boltzmann constant (J/K)
        self.epsilon_0 = 8.854e-12  # Permittivity of free space
        self.mu_0 = 4 * math.pi * 1e-7  # Permeability of free space

        # Electromagnetic spectrum
        self.spectrum = {
            "radio": (1e3, 1e9),
            "microwave": (1e9, 1e12),
            "infrared": (1e12, 3.8e14),
            "visible": (3.8e14, 7.5e14),
            "ultraviolet": (7.5e14, 3e17),
            "x_ray": (3e17, 3e19),
            "gamma": (3e19, 1e24)
        }

    def light_intensity(self, power_w: float, distance_m: float) -> float:
        """
        Calculate light intensity using inverse square law.

        I = P / (4πr²)

        Q24:35 describes light and its illumination, which follows
        the inverse square law in free space.

        Args:
            power_w: Power of light source in Watts
            distance_m: Distance from source in meters

        Returns:
            Intensity in W/m²
        """
        if distance_m <= 0:
            raise ValueError(f"Distance must be positive, got {distance_m}")

        intensity = power_w / (4 * math.pi * (distance_m ** 2))
        return intensity

    def refraction_in_media(self, incident_angle_deg: float,
                           medium: str = "water") -> Dict[str, float]:
        """
        Calculate refraction using Snell's law.

        n₁·sin(θ₁) = n₂·sin(θ₂)

        Q24:35 mentions glass in the light metaphor - glass refracts light,
        illustrating how guidance is transmitted through different media.

        Args:
            incident_angle_deg: Angle of incidence in degrees
            medium: Target medium ("water", "glass", "diamond")

        Returns:
            Dictionary with refraction calculations
        """
        # Refractive indices
        refractive_indices = {
            "vacuum": 1.0,
            "air": 1.0003,
            "water": 1.333,
            "glass": 1.5,
            "diamond": 2.419
        }

        n1 = refractive_indices["air"]
        n2 = refractive_indices.get(medium, 1.5)

        incident_rad = math.radians(incident_angle_deg)

        # Snell's law
        sin_refracted = (n1 / n2) * math.sin(incident_rad)

        if sin_refracted > 1:
            # Total internal reflection
            return {
                "incident_angle_deg": incident_angle_deg,
                "medium": medium,
                "n1": n1,
                "n2": n2,
                "refraction_type": "TOTAL_INTERNAL_REFLECTION",
                "critical_angle_deg": math.degrees(math.asin(n1 / n2)),
                "refracted_angle_deg": None
            }

        refracted_rad = math.asin(sin_refracted)
        refracted_deg = math.degrees(refracted_rad)

        # Fresnel reflection coefficient (perpendicular incidence)
        reflection_coeff = ((n1 - n2) / (n1 + n2)) ** 2

        return {
            "incident_angle_deg": incident_angle_deg,
            "incident_angle_rad": incident_rad,
            "medium": medium,
            "n1_air": n1,
            "n2_medium": n2,
            "refracted_angle_deg": refracted_deg,
            "refracted_angle_rad": refracted_rad,
            "refraction_type": "NORMAL_REFRACTION",
            "reflection_coefficient": reflection_coeff,
            "transmission_coefficient": 1 - reflection_coeff,
            "quranic_reference": "Q24:35",
            "physics_basis": "Snell's law of refraction"
        }

    def electromagnetic_spectrum(self) -> Dict[str, any]:
        """
        Return the complete electromagnetic spectrum with properties.

        Q24:35 describes light as carrying illumination/guidance.
        The full spectrum represents all forms of EM radiation.

        Returns:
            Dictionary mapping spectrum regions to properties
        """
        spectrum_data = {
            "reference": "Q24:35",
            "speed_of_light_m_s": self.c,
            "regions": {}
        }

        for region, (f_min, f_max) in self.spectrum.items():
            lambda_max = self.c / f_min
            lambda_min = self.c / f_max
            energy_min = self.h * f_min
            energy_max = self.h * f_max

            spectrum_data["regions"][region] = {
                "frequency_range_hz": (f_min, f_max),
                "frequency_min_hz": f_min,
                "frequency_max_hz": f_max,
                "wavelength_range_m": (lambda_max, lambda_min),
                "wavelength_min_m": lambda_min,
                "wavelength_max_m": lambda_max,
                "energy_range_j": (energy_min, energy_max),
                "energy_min_j": energy_min,
                "energy_max_j": energy_max,
                "energy_min_ev": energy_min / 1.602e-19,
                "energy_max_ev": energy_max / 1.602e-19
            }

        return spectrum_data

    def doppler_shift(self, source_frequency_hz: float,
                     relative_velocity_m_s: float,
                     approaching: bool = True) -> Dict[str, float]:
        """
        Calculate Doppler shift for electromagnetic radiation.

        f' = f · √((1±β)/(1∓β)) where β = v/c

        Q51:47 mentions the expanding heavens, which relates to
        cosmological redshift (Doppler effect over cosmic distances).

        Args:
            source_frequency_hz: Source frequency in Hz
            relative_velocity_m_s: Relative velocity in m/s
            approaching: True if source approaching, False if receding

        Returns:
            Dictionary with Doppler calculations
        """
        beta = relative_velocity_m_s / self.c

        if beta >= 1:
            raise ValueError(f"Velocity cannot equal or exceed speed of light")

        if approaching:
            shifted_freq = source_frequency_hz * math.sqrt((1 + beta) / (1 - beta))
        else:
            shifted_freq = source_frequency_hz * math.sqrt((1 - beta) / (1 + beta))

        wavelength_source = self.c / source_frequency_hz
        wavelength_shifted = self.c / shifted_freq

        return {
            "source_frequency_hz": source_frequency_hz,
            "source_wavelength_m": wavelength_source,
            "relative_velocity_m_s": relative_velocity_m_s,
            "relative_velocity_c": beta,
            "motion": "APPROACHING" if approaching else "RECEDING",
            "shifted_frequency_hz": shifted_freq,
            "shifted_wavelength_m": wavelength_shifted,
            "frequency_ratio": shifted_freq / source_frequency_hz,
            "wavelength_ratio": wavelength_shifted / wavelength_source,
            "quranic_reference": "Q51:47",
            "physics_basis": "Relativistic Doppler effect"
        }

    def blackbody_radiation(self, temperature_k: float) -> Dict[str, float]:
        """
        Calculate blackbody radiation properties.

        Planck's law: intensity per wavelength varies with temperature.

        Q24:35 describes Allah's light illuminating the heavens and earth.
        All objects emit thermal radiation (visible or infrared).

        Args:
            temperature_k: Temperature in Kelvin

        Returns:
            Dictionary with blackbody radiation properties
        """
        # Wien's displacement law
        wien_constant = 2.898e-3  # m·K
        peak_wavelength = wien_constant / temperature_k

        # Stefan-Boltzmann law (power per unit area)
        sigma = 5.67e-8  # Stefan-Boltzmann constant W/(m²·K⁴)
        power_per_area = sigma * (temperature_k ** 4)

        # Determine visible radiation fraction (rough estimate)
        visible_fraction = 0.0 if temperature_k < 1000 else min(
            (temperature_k - 1000) / 4000, 0.5
        )

        return {
            "temperature_k": temperature_k,
            "temperature_c": temperature_k - 273.15,
            "peak_wavelength_m": peak_wavelength,
            "peak_wavelength_nm": peak_wavelength * 1e9,
            "peak_frequency_hz": self.c / peak_wavelength,
            "total_power_w_m2": power_per_area,
            "visible_fraction": visible_fraction,
            "infrared_fraction": 1 - visible_fraction,
            "quranic_reference": "Q24:35",
            "physics_basis": "Wien's law and Stefan-Boltzmann law"
        }

    def guidance_metaphor_to_physics(self) -> Dict[str, any]:
        """
        Map Quranic guidance metaphors to physical light properties.

        Q24:35 uses light as a metaphor for divine guidance.
        This method explores the physical parallels.

        Returns:
            Dictionary mapping metaphorical concepts to physics
        """
        mappings = {
            "reference": "Q24:35",
            "metaphor_analysis": "Light as guidance and illumination",
            "mappings": [
                {
                    "metaphor": "Light illuminates darkness",
                    "physical_property": "Intensity increases with proximity (inverse square law)",
                    "equation": "I = P/(4πr²)",
                    "interpretation": "Guidance becomes clearer when actively pursued"
                },
                {
                    "metaphor": "Light is transmitted through pure glass",
                    "physical_property": "Transmission coefficient depends on medium clarity",
                    "equation": "T = 1 - R = 1 - ((n₁-n₂)/(n₁+n₂))²",
                    "interpretation": "Pure understanding receives full guidance; obstacles obstruct"
                },
                {
                    "metaphor": "Light is reflected from mirrors",
                    "physical_property": "Reflection coefficient depends on surface properties",
                    "equation": "R = ((n₁-n₂)/(n₁+n₂))²",
                    "interpretation": "Reflection of guidance through exemplary conduct"
                },
                {
                    "metaphor": "Light travels in straight lines",
                    "physical_property": "Light follows geodesics (curved in gravity)",
                    "equation": "c = constant in local inertial frame",
                    "interpretation": "Guidance has consistency and structure"
                },
                {
                    "metaphor": "Light upon light",
                    "physical_property": "Constructive interference increases intensity",
                    "equation": "I_total = I₁ + I₂ + 2√(I₁I₂)·cos(δ)",
                    "interpretation": "Multiple sources of guidance reinforce each other"
                },
                {
                    "metaphor": "Blessed olive tree produces pure oil",
                    "physical_property": "Source quality determines radiation purity",
                    "equation": "Emission spectrum depends on source composition",
                    "interpretation": "Pure source yields clear guidance"
                }
            ]
        }

        return mappings

    def light_polarization(self, incident_intensity_w_m2: float,
                          polarizer_angle_deg: float) -> Dict[str, float]:
        """
        Calculate intensity after passing through polarizers.

        Malus's law: I_transmitted = I₀·cos²(θ)

        Args:
            incident_intensity_w_m2: Incident intensity in W/m²
            polarizer_angle_deg: Angle of polarizer in degrees

        Returns:
            Dictionary with polarization calculations
        """
        angle_rad = math.radians(polarizer_angle_deg)
        transmitted_intensity = incident_intensity_w_m2 * (math.cos(angle_rad) ** 2)

        return {
            "incident_intensity_w_m2": incident_intensity_w_m2,
            "polarizer_angle_deg": polarizer_angle_deg,
            "transmitted_intensity_w_m2": transmitted_intensity,
            "attenuation_factor": transmitted_intensity / incident_intensity_w_m2,
            "attenuation_percent": 100 * (1 - transmitted_intensity / incident_intensity_w_m2),
            "law": "Malus's law: I = I₀·cos²(θ)"
        }


def demonstrate_light_radiation():
    """Demonstrate light and radiation functionality."""
    rad = ElectromagneticRadiation()

    print("=" * 70)
    print("QURANIC LIGHT AND ELECTROMAGNETIC RADIATION")
    print("=" * 70)

    # Light intensity
    print("\n1. LIGHT INTENSITY (Q24:35)")
    intensity_1m = rad.light_intensity(100, 1)
    intensity_10m = rad.light_intensity(100, 10)
    print(f"   At 1m: {intensity_1m:.2f} W/m²")
    print(f"   At 10m: {intensity_10m:.2f} W/m²")
    print(f"   Ratio (inverse square law): {intensity_1m/intensity_10m:.1f}x")

    # Refraction
    print("\n2. REFRACTION IN GLASS (Q24:35)")
    refract = rad.refraction_in_media(30, "glass")
    print(f"   Incident angle: {refract['incident_angle_deg']:.1f}°")
    print(f"   Refracted angle: {refract['refracted_angle_deg']:.1f}°")
    print(f"   Transmission: {refract['transmission_coefficient']:.1%}")

    # Electromagnetic spectrum
    print("\n3. ELECTROMAGNETIC SPECTRUM")
    spec = rad.electromagnetic_spectrum()
    for region in ["visible", "infrared", "ultraviolet"]:
        data = spec["regions"][region]
        print(f"   {region.upper()}: {data['wavelength_min_m']:.2e} to {data['wavelength_max_m']:.2e} m")

    # Doppler shift
    print("\n4. DOPPLER SHIFT (Q51:47 - Expanding Universe)")
    doppler = rad.doppler_shift(1e14, 1e7, approaching=False)  # Galaxy receding
    print(f"   Receding velocity: {doppler['relative_velocity_m_s']/1e6:.1f}×10⁶ m/s")
    print(f"   Frequency ratio: {doppler['frequency_ratio']:.4f}")

    # Blackbody radiation
    print("\n5. BLACKBODY RADIATION (Q24:35)")
    bb_sun = rad.blackbody_radiation(5778)
    bb_earth = rad.blackbody_radiation(288)
    print(f"   Sun (5778 K): peak at {bb_sun['peak_wavelength_nm']:.0f} nm (yellow)")
    print(f"   Earth (288 K): peak at {bb_earth['peak_wavelength_nm']:.0f} nm (infrared)")

    # Guidance metaphor
    print("\n6. GUIDANCE METAPHOR TO PHYSICS")
    metaphors = rad.guidance_metaphor_to_physics()
    for mapping in metaphors["mappings"][:2]:
        print(f"   '{mapping['metaphor']}'")
        print(f"     → {mapping['physical_property']}")


if __name__ == "__main__":
    demonstrate_light_radiation()
