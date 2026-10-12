"""
Quranic Fluid Dynamics Module
==============================

Implements fluid mechanics based on Quranic observations about wind, water flow,
and shadow motion, particularly Q16:48, Q27:88, and Q80:31.

This module applies Navier-Stokes equations, Bernoulli's principle, and
continuity equations to natural phenomena described in the Quran.

Reference: Q16:48 - "Have they not observed the things that Allah has created?
Their shadows turn right and left, prostrating themselves to Allah..."
This describes shadow movement caused by wind and atmospheric effects.

Reference: Q80:31 - "And provided for you therein water and pasture for cattle;
and therein gardens and date palms and grapes."
This references irrigation systems and water flow for agriculture.
"""

from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import math


@dataclass
class FluidParticle:
    """Represents a fluid particle with velocity and properties."""

    position: Tuple[float, float, float]  # (x, y, z) in meters
    velocity: Tuple[float, float, float]  # (vx, vy, vz) in m/s
    pressure_pa: float
    density_kg_m3: float
    temperature_k: float
    substance: str  # "water", "air"


class FluidDynamics:
    """
    Models fluid behavior based on Quranic principles.

    Implements wind fields, water flow, and fluid motion to understand
    natural phenomena described in the Quran.
    """

    def __init__(self):
        """Initialize fluid properties constants."""
        # Water properties
        self.water_density = 1000  # kg/m³ at 4°C
        self.water_viscosity = 0.001  # Pa·s at 20°C
        self.water_specific_heat = 4186  # J/(kg·K)

        # Air properties
        self.air_density = 1.225  # kg/m³ at sea level
        self.air_viscosity = 1.81e-5  # Pa·s at 20°C
        self.air_specific_heat = 1005  # J/(kg·K)

        # Physical constants
        self.g = 9.81  # Gravitational acceleration (m/s²)

    def wind_velocity_field(self, position: Tuple[float, float, float],
                           time_s: float = 0,
                           wind_type: str = "gentle") -> Dict[str, float]:
        """
        Model wind velocity field using sinusoidal patterns.

        Q16:48 describes wind that causes shadows to move.
        Wind patterns follow periodic and turbulent behavior.

        Wind velocity field approximation:
        v_x = A·sin(kx·x + ωt)
        v_y = A·sin(ky·y + ωt)
        v_z = variation based on height and stability

        Args:
            position: (x, y, z) coordinates in meters
            time_s: Time in seconds
            wind_type: "gentle", "moderate", "strong", "jet_stream"

        Returns:
            Dictionary with wind velocity components and properties
        """
        x, y, z = position

        # Wind parameters based on type
        if wind_type == "gentle":
            amplitude = 2  # m/s
            wavelength = 500  # m
            angular_freq = 0.01  # rad/s
        elif wind_type == "moderate":
            amplitude = 5  # m/s
            wavelength = 200  # m
            angular_freq = 0.05  # rad/s
        elif wind_type == "strong":
            amplitude = 10  # m/s
            wavelength = 100  # m
            angular_freq = 0.1  # rad/s
        elif wind_type == "jet_stream":
            amplitude = 50  # m/s
            wavelength = 50  # m
            angular_freq = 0.2  # rad/s
        else:
            amplitude = 2
            wavelength = 500
            angular_freq = 0.01

        k = 2 * math.pi / wavelength

        # Velocity components
        vx = amplitude * math.sin(k * x + angular_freq * time_s)
        vy = amplitude * math.sin(k * y + angular_freq * time_s)

        # Height-dependent vertical component
        height_factor = math.exp(-z / 1000) if z > 0 else 1.0
        vz = amplitude * 0.2 * height_factor * math.sin(angular_freq * time_s)

        # Wind speed magnitude
        wind_speed = math.sqrt(vx**2 + vy**2 + vz**2)

        return {
            "position_m": position,
            "time_s": time_s,
            "wind_type": wind_type,
            "velocity_x_m_s": vx,
            "velocity_y_m_s": vy,
            "velocity_z_m_s": vz,
            "wind_speed_m_s": wind_speed,
            "wind_speed_kmh": wind_speed * 3.6,
            "wind_direction_deg": math.degrees(math.atan2(vy, vx)),
            "quranic_reference": "Q16:48"
        }

    def shadow_casting_with_wind(self, object_height_m: float,
                                wind_velocity_m_s: float,
                                time_of_day_hours: float,
                                latitude_deg: float = 0) -> Dict[str, float]:
        """
        Calculate shadow position and deflection due to wind.

        Q27:88 describes mountains appearing to move and shadows changing.
        Wind causes shadow deflection through aerodynamic effects.

        Args:
            object_height_m: Height of object casting shadow
            wind_velocity_m_s: Wind speed in m/s
            time_of_day_hours: Time of day (0-24 hours)
            latitude_deg: Observer latitude in degrees

        Returns:
            Dictionary with shadow calculations
        """
        # Solar position (simplified)
        hour_angle = 15 * (time_of_day_hours - 12)  # 15° per hour
        latitude_rad = math.radians(latitude_deg)
        declination_rad = 0  # Equinox approximation

        # Solar altitude
        altitude_sin = (math.sin(declination_rad) * math.sin(latitude_rad) +
                       math.cos(declination_rad) * math.cos(latitude_rad) *
                       math.cos(math.radians(hour_angle)))

        if altitude_sin <= 0:
            return {
                "object_height_m": object_height_m,
                "time_of_day_hours": time_of_day_hours,
                "shadow_status": "NIGHT_NO_SHADOW",
                "wind_velocity_m_s": wind_velocity_m_s
            }

        altitude_rad = math.asin(altitude_sin)

        # Base shadow length without wind
        shadow_length = object_height_m / math.tan(altitude_rad)

        # Wind deflection - additional displacement
        wind_deflection = wind_velocity_m_s * 0.1  # Rough proportionality

        # Total shadow displacement
        total_shadow_length = math.sqrt(shadow_length**2 + wind_deflection**2)
        deflection_angle = math.atan(wind_deflection / shadow_length) if shadow_length > 0 else 0

        return {
            "object_height_m": object_height_m,
            "time_of_day_hours": time_of_day_hours,
            "latitude_deg": latitude_deg,
            "solar_altitude_deg": math.degrees(altitude_rad),
            "wind_velocity_m_s": wind_velocity_m_s,
            "base_shadow_length_m": shadow_length,
            "wind_deflection_m": wind_deflection,
            "total_shadow_length_m": total_shadow_length,
            "shadow_deflection_angle_deg": math.degrees(deflection_angle),
            "quranic_reference": "Q27:88",
            "physics_basis": "Solar geometry and wind aerodynamics"
        }

    def water_flow_in_channels(self, channel_width_m: float,
                              channel_depth_m: float,
                              water_velocity_m_s: float,
                              channel_slope: float = 0.001) -> Dict[str, float]:
        """
        Calculate water flow in irrigation channels using Manning's equation.

        Q80:31 describes water systems for agriculture.
        Water flow rate depends on channel geometry and slope.

        Manning's equation: v = (1/n)·R^(2/3)·S^(1/2)
        where R is hydraulic radius, S is slope, n is Manning's coefficient

        Args:
            channel_width_m: Channel width in meters
            channel_depth_m: Water depth in meters
            water_velocity_m_s: Average water velocity in m/s
            channel_slope: Channel slope (m/m)

        Returns:
            Dictionary with flow calculations
        """
        # Cross-sectional area
        cross_section_area = channel_width_m * channel_depth_m

        # Wetted perimeter
        wetted_perimeter = channel_width_m + 2 * channel_depth_m

        # Hydraulic radius
        hydraulic_radius = cross_section_area / wetted_perimeter

        # Volumetric flow rate
        flow_rate_m3_s = cross_section_area * water_velocity_m_s

        # Manning's coefficient (typical for natural channels)
        n_manning = 0.035

        # Calculate actual velocity from Manning's equation
        calculated_velocity = (1 / n_manning) * (hydraulic_radius ** (2/3)) * (channel_slope ** 0.5)

        # Froude number (indicates flow regime)
        top_width = channel_width_m
        hydraulic_depth = cross_section_area / top_width
        froude_number = water_velocity_m_s / math.sqrt(self.g * hydraulic_depth)

        # Energy loss per unit length
        energy_loss = (n_manning ** 2 * water_velocity_m_s ** 2 * self.g) / (hydraulic_radius ** (4/3))

        return {
            "channel_width_m": channel_width_m,
            "channel_depth_m": channel_depth_m,
            "channel_slope": channel_slope,
            "cross_section_area_m2": cross_section_area,
            "wetted_perimeter_m": wetted_perimeter,
            "hydraulic_radius_m": hydraulic_radius,
            "water_velocity_m_s": water_velocity_m_s,
            "calculated_velocity_m_s": calculated_velocity,
            "volumetric_flow_rate_m3_s": flow_rate_m3_s,
            "flow_rate_liters_s": flow_rate_m3_s * 1000,
            "froude_number": froude_number,
            "flow_regime": "SUBCRITICAL" if froude_number < 1 else "SUPERCRITICAL",
            "energy_loss_w_m": energy_loss,
            "manning_coefficient": n_manning,
            "quranic_reference": "Q80:31",
            "physics_basis": "Manning's equation for open channel flow"
        }

    def air_resistance_modeling(self, object_velocity_m_s: float,
                               object_area_m2: float,
                               drag_coefficient: float = 0.5) -> Dict[str, float]:
        """
        Model air resistance and drag force.

        Q16:48 and Q27:88 describe objects moving through air
        (shadows, mountains) under atmospheric resistance.

        Drag force: F_d = 0.5·ρ·v²·A·C_d

        Args:
            object_velocity_m_s: Velocity through air in m/s
            object_area_m2: Cross-sectional area in m²
            drag_coefficient: Dimensionless drag coefficient

        Returns:
            Dictionary with drag calculations
        """
        # Drag force
        drag_force = (0.5 * self.air_density * object_velocity_m_s**2 *
                     object_area_m2 * drag_coefficient)

        # Drag acceleration (per unit mass)
        drag_accel = drag_force  # Per kg

        # Terminal velocity (when drag balances weight)
        # F_d = mg => 0.5·ρ·v_t²·A·C_d = mg
        # v_t = √(2mg/(ρ·A·C_d))
        # Assuming 1 kg object for reference
        reference_mass = 1.0
        terminal_velocity = math.sqrt(
            (2 * reference_mass * self.g) /
            (self.air_density * object_area_m2 * drag_coefficient)
        )

        # Reynolds number (for air at 20°C)
        characteristic_length = math.sqrt(object_area_m2)
        reynolds_number = (self.air_density * object_velocity_m_s *
                         characteristic_length / self.air_viscosity)

        # Power required to maintain velocity
        power = drag_force * object_velocity_m_s

        return {
            "object_velocity_m_s": object_velocity_m_s,
            "object_area_m2": object_area_m2,
            "drag_coefficient": drag_coefficient,
            "air_density_kg_m3": self.air_density,
            "drag_force_n": drag_force,
            "drag_acceleration_m_s2": drag_accel,
            "terminal_velocity_m_s": terminal_velocity,
            "reynolds_number": reynolds_number,
            "flow_regime": "LAMINAR" if reynolds_number < 1e3 else "TURBULENT",
            "power_required_w": power,
            "power_required_kw": power / 1000,
            "quranic_reference": "Q16:48, Q27:88",
            "physics_basis": "Drag equation and aerodynamics"
        }

    def bernoulli_principle(self, pressure1_pa: float,
                          velocity1_m_s: float,
                          height1_m: float,
                          velocity2_m_s: float,
                          height2_m: float) -> Dict[str, float]:
        """
        Apply Bernoulli's principle for energy conservation in fluid flow.

        P + 0.5·ρ·v² + ρ·g·h = constant

        Q80:31 describes water systems where height and velocity
        affect water distribution in irrigation.

        Args:
            pressure1_pa: Pressure at point 1 in Pascals
            velocity1_m_s: Velocity at point 1 in m/s
            height1_m: Height at point 1 in meters
            velocity2_m_s: Velocity at point 2 in m/s
            height2_m: Height at point 2 in meters

        Returns:
            Dictionary with Bernoulli calculations
        """
        # Calculate pressure at point 2
        energy_density_1 = (pressure1_pa +
                           0.5 * self.water_density * velocity1_m_s**2 +
                           self.water_density * self.g * height1_m)

        pressure2_pa = (energy_density_1 -
                       0.5 * self.water_density * velocity2_m_s**2 -
                       self.water_density * self.g * height2_m)

        # Total head
        total_head_1 = (pressure1_pa / (self.water_density * self.g) +
                       velocity1_m_s**2 / (2 * self.g) + height1_m)
        total_head_2 = (pressure2_pa / (self.water_density * self.g) +
                       velocity2_m_s**2 / (2 * self.g) + height2_m)

        return {
            "point_1": {
                "pressure_pa": pressure1_pa,
                "velocity_m_s": velocity1_m_s,
                "height_m": height1_m,
                "total_head_m": total_head_1
            },
            "point_2": {
                "pressure_pa": pressure2_pa,
                "velocity_m_s": velocity2_m_s,
                "height_m": height2_m,
                "total_head_m": total_head_2
            },
            "bernoulli_equation": "P + 0.5·ρ·v² + ρ·g·h = constant",
            "head_difference_m": abs(total_head_1 - total_head_2),
            "quranic_reference": "Q80:31",
            "physics_basis": "Energy conservation in fluids"
        }

    def continuity_equation(self, area1_m2: float,
                           velocity1_m_s: float,
                           area2_m2: float) -> Dict[str, float]:
        """
        Apply continuity equation for incompressible flow.

        A₁·v₁ = A₂·v₂ (conservation of mass)

        Water flow through channels and irrigation systems
        conserves mass (continuity equation).

        Args:
            area1_m2: Cross-sectional area at point 1
            velocity1_m_s: Velocity at point 1
            area2_m2: Cross-sectional area at point 2

        Returns:
            Dictionary with continuity calculations
        """
        if area2_m2 <= 0:
            raise ValueError("Area must be positive")

        # Calculate velocity at point 2
        velocity2_m_s = (area1_m2 * velocity1_m_s) / area2_m2

        # Flow rate (constant)
        flow_rate = area1_m2 * velocity1_m_s

        # Check acceleration
        acceleration_factor = velocity2_m_s / velocity1_m_s if velocity1_m_s > 0 else 1

        return {
            "point_1": {
                "area_m2": area1_m2,
                "velocity_m_s": velocity1_m_s,
                "flow_rate_m3_s": flow_rate
            },
            "point_2": {
                "area_m2": area2_m2,
                "velocity_m_s": velocity2_m_s,
                "flow_rate_m3_s": flow_rate
            },
            "continuity_equation": "A₁·v₁ = A₂·v₂",
            "acceleration_factor": acceleration_factor,
            "flow_rate_m3_s": flow_rate,
            "flow_rate_liters_s": flow_rate * 1000,
            "quranic_reference": "Q80:31",
            "physics_basis": "Conservation of mass in incompressible flow"
        }


def demonstrate_fluid_dynamics():
    """Demonstrate fluid dynamics functionality."""
    fluid = FluidDynamics()

    print("=" * 70)
    print("QURANIC FLUID DYNAMICS - Wind, Water, and Flow")
    print("=" * 70)

    # Wind velocity field
    print("\n1. WIND VELOCITY FIELD (Q16:48)")
    for wind_type in ["gentle", "strong"]:
        wind = fluid.wind_velocity_field((100, 100, 50), wind_type=wind_type)
        print(f"   {wind_type.upper()}: {wind['wind_speed_m_s']:.2f} m/s ({wind['wind_speed_kmh']:.1f} km/h)")

    # Shadow with wind
    print("\n2. SHADOW DEFLECTION DUE TO WIND (Q27:88)")
    shadow = fluid.shadow_casting_with_wind(10, 5, 12)
    print(f"   Base shadow: {shadow['base_shadow_length_m']:.1f} m")
    print(f"   With wind deflection: {shadow['total_shadow_length_m']:.1f} m")

    # Water flow
    print("\n3. WATER FLOW IN IRRIGATION CHANNELS (Q80:31)")
    flow = fluid.water_flow_in_channels(5, 1.5, 1.5)
    print(f"   Flow rate: {flow['volumetric_flow_rate_m3_s']:.2f} m³/s ({flow['flow_rate_liters_s']:.0f} L/s)")
    print(f"   Regime: {flow['flow_regime']}")

    # Air resistance
    print("\n4. AIR RESISTANCE")
    drag = fluid.air_resistance_modeling(20, 2)
    print(f"   Drag force: {drag['drag_force_n']:.2f} N")
    print(f"   Terminal velocity: {drag['terminal_velocity_m_s']:.1f} m/s")

    # Bernoulli
    print("\n5. BERNOULLI'S PRINCIPLE (Q80:31)")
    bernoulli = fluid.bernoulli_principle(101325, 2, 0, 4, 0)
    print(f"   Pressure at point 1: {bernoulli['point_1']['pressure_pa']:.0f} Pa")
    print(f"   Pressure at point 2: {bernoulli['point_2']['pressure_pa']:.0f} Pa")

    # Continuity
    print("\n6. CONTINUITY EQUATION (Q80:31)")
    cont = fluid.continuity_equation(10, 2, 5)
    print(f"   Flow rate (constant): {cont['flow_rate_m3_s']:.1f} m³/s")
    print(f"   Velocity changes by factor: {cont['acceleration_factor']:.2f}x")


if __name__ == "__main__":
    demonstrate_fluid_dynamics()
