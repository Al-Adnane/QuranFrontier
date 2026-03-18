"""
Engineering Hydraulics Module - Quranic Principles
=================================================
Implements hydraulic systems from Quranic water management examples.

Quranic References:
- Q2:164: Water as sustenance for all living things
- Q80:31: "Water brought forth from the earth"
- Q21:30: "From water, We made every living thing"
- Q25:48-49: Rain systems and water management
- Q21:78: Water systems and farming

This module covers water pressure, flow dynamics, irrigation engineering,
and ancient Nabataean-style water systems referenced in Islamic history.
"""

from dataclasses import dataclass
from typing import Dict, Tuple, Optional
import math


@dataclass
class FluidProperties:
    """Fluid properties specification"""
    name: str
    density: float  # kg/m³
    viscosity: float  # Pa·s (dynamic)
    kinematic_viscosity: float  # m²/s
    bulk_modulus: float  # Pa
    surface_tension: float  # N/m


class Hydraulics:
    """
    Hydraulic engineering based on Quranic water principles.

    References:
    - Q2:164: "And the variation in the winds and clouds"
    - Q80:31: Water bringing forth sustenance
    - Q21:30: All living things from water
    """

    # Fluid properties at standard conditions (20°C, 1 atm)
    FLUIDS: Dict[str, FluidProperties] = {
        "fresh_water": FluidProperties(
            name="Fresh Water",
            density=1000.0,  # kg/m³
            viscosity=0.001,  # Pa·s
            kinematic_viscosity=1.0e-6,  # m²/s
            bulk_modulus=2.1e9,  # Pa
            surface_tension=0.073  # N/m
        ),
        "seawater": FluidProperties(
            name="Seawater",
            density=1025.0,  # kg/m³ (includes salts)
            viscosity=0.001,  # Pa·s
            kinematic_viscosity=1.0e-6,  # m²/s
            bulk_modulus=2.3e9,  # Pa
            surface_tension=0.072  # N/m
        ),
        "irrigation_water": FluidProperties(
            name="Irrigation Water",
            density=1005.0,  # kg/m³ (slight sediment)
            viscosity=0.0012,  # Pa·s
            kinematic_viscosity=1.2e-6,  # m²/s
            bulk_modulus=2.0e9,  # Pa
            surface_tension=0.070  # N/m
        )
    }

    # Pipe roughness values (absolute roughness in meters)
    PIPE_MATERIALS = {
        "cast_iron": 0.00026,
        "galvanized_steel": 0.00015,
        "concrete": 0.00045,
        "ceramic": 0.0000015,
        "pvc": 0.0000015
    }

    def __init__(self):
        """Initialize hydraulics framework"""
        self.fluid_default = "fresh_water"

    def water_pressure(self, depth: float, fluid: str = None) -> Dict[str, float]:
        """
        Calculate hydrostatic pressure at depth.

        Formula: P = ρgh + P₀
        Where: ρ = fluid density, g = gravity, h = depth, P₀ = atmospheric

        Args:
            depth: Depth in meters
            fluid: Fluid type name

        Returns:
            Pressure analysis at given depth

        Reference: Q2:164 - Water systems and pressure
        """
        if fluid is None:
            fluid = self.fluid_default

        if fluid not in self.FLUIDS:
            raise ValueError(f"Fluid '{fluid}' not found")

        f = self.FLUIDS[fluid]

        # Constants
        g = 9.81  # m/s² (gravity)
        p_atm = 101325.0  # Pa (atmospheric pressure at sea level)

        # Hydrostatic pressure
        gauge_pressure = f.density * g * depth  # Pa (gauge pressure, relative)
        absolute_pressure = gauge_pressure + p_atm  # Pa (absolute)

        return {
            "depth_m": depth,
            "fluid": fluid,
            "density_kg_m3": f.density,
            "gauge_pressure_pa": gauge_pressure,
            "gauge_pressure_bar": gauge_pressure / 1e5,
            "gauge_pressure_psi": gauge_pressure / 6894.76,
            "absolute_pressure_pa": absolute_pressure,
            "absolute_pressure_bar": absolute_pressure / 1e5,
            "absolute_pressure_psi": absolute_pressure / 6894.76,
            "pressure_equivalent_water_column_m": gauge_pressure / (f.density * g)
        }

    def flow_rate_calculation(self, pipe_diameter: float, fluid_velocity: float,
                             fluid: str = None) -> Dict[str, float]:
        """
        Calculate volumetric flow rate.

        Formula: Q = A × V = (π × d² / 4) × V

        Args:
            pipe_diameter: Pipe diameter in meters
            fluid_velocity: Flow velocity in m/s
            fluid: Fluid type

        Returns:
            Flow rate analysis

        Reference: Q80:31 - Water flowing from the earth
        """
        if fluid is None:
            fluid = self.fluid_default

        if fluid not in self.FLUIDS:
            raise ValueError(f"Fluid '{fluid}' not found")

        # Cross-sectional area (m²)
        radius = pipe_diameter / 2
        area = math.pi * (radius ** 2)

        # Volumetric flow rate (m³/s)
        flow_rate_m3_s = area * fluid_velocity

        # Alternative units
        flow_rate_liters_min = flow_rate_m3_s * 60000  # L/min
        flow_rate_gpm = flow_rate_m3_s * 15850.4  # US GPM

        f = self.FLUIDS[fluid]
        mass_flow_rate = flow_rate_m3_s * f.density  # kg/s

        return {
            "pipe_diameter_m": pipe_diameter,
            "pipe_radius_m": radius,
            "cross_section_area_m2": area,
            "fluid_velocity_m_s": fluid_velocity,
            "volumetric_flow_rate_m3_s": flow_rate_m3_s,
            "volumetric_flow_rate_liters_min": flow_rate_liters_min,
            "volumetric_flow_rate_gpm": flow_rate_gpm,
            "mass_flow_rate_kg_s": mass_flow_rate,
            "fluid": fluid
        }

    def pump_selection(self, water_column_height: float, desired_flow_rate: float,
                      efficiency: float = 0.75, fluid: str = None) -> Dict[str, float]:
        """
        Select appropriate pump based on required head and flow.

        Power = (ρ × g × Q × H) / η
        Where: Q = flow rate, H = head, η = efficiency

        Args:
            water_column_height: Pump head in meters
            desired_flow_rate: Desired flow in m³/s
            efficiency: Pump efficiency (0-1)
            fluid: Fluid type

        Returns:
            Pump specifications and power requirements

        Reference: Q21:78 - Water management systems
        """
        if fluid is None:
            fluid = self.fluid_default

        if fluid not in self.FLUIDS:
            raise ValueError(f"Fluid '{fluid}' not found")

        f = self.FLUIDS[fluid]
        g = 9.81

        # Hydraulic power (ideal, no losses)
        hydraulic_power = (f.density * g * desired_flow_rate * water_column_height)

        # Shaft power (with efficiency loss)
        shaft_power = hydraulic_power / efficiency

        # Convert to different power units
        shaft_power_kw = shaft_power / 1000
        shaft_power_hp = shaft_power_kw / 0.7457  # 1 kW = 0.7457 hp

        # Typical pump selections by head and capacity
        if shaft_power_kw < 1:
            pump_category = "Small submersible pump"
        elif shaft_power_kw < 10:
            pump_category = "Household/garden pump"
        elif shaft_power_kw < 50:
            pump_category = "Agricultural pump"
        elif shaft_power_kw < 200:
            pump_category = "Industrial irrigation pump"
        else:
            pump_category = "Large industrial pump"

        # NPSH (Net Positive Suction Head) requirement (simplified)
        npsh_required = 0.5 + (shaft_power_kw / 50)

        return {
            "head_m": water_column_height,
            "desired_flow_rate_m3_s": desired_flow_rate,
            "desired_flow_liters_min": desired_flow_rate * 60000,
            "pump_efficiency": efficiency,
            "hydraulic_power_w": hydraulic_power,
            "shaft_power_w": shaft_power,
            "shaft_power_kw": shaft_power_kw,
            "shaft_power_hp": shaft_power_hp,
            "pump_category": pump_category,
            "npsh_required_m": npsh_required,
            "fluid": fluid
        }

    def channel_design(self, channel_bottom_width: float, channel_depth: float,
                      channel_slope: float, channel_roughness: float = 0.03,
                      fluid: str = None) -> Dict[str, float]:
        """
        Design open channel for water flow (irrigation channels).

        Using Manning equation: Q = (A × R^(2/3) × √S) / n
        Where: A = area, R = hydraulic radius, S = slope, n = roughness

        Args:
            channel_bottom_width: Width at channel bottom in meters
            channel_depth: Water depth in meters
            channel_slope: Channel slope (m/m, dimensionless)
            channel_roughness: Manning's n (typically 0.02-0.05)
            fluid: Fluid type

        Returns:
            Channel flow capacity and design analysis

        Reference: Q25:48-49 - Rain systems and water flow
        """
        if fluid is None:
            fluid = self.fluid_default

        # Cross-sectional area (rectangular channel simplified)
        area = channel_bottom_width * channel_depth

        # Wetted perimeter (bottom + 2 sides)
        wetted_perimeter = channel_bottom_width + (2 * channel_depth)

        # Hydraulic radius = Area / Wetted Perimeter
        hydraulic_radius = area / wetted_perimeter if wetted_perimeter > 0 else 0

        # Manning equation for flow capacity
        # Q = (A × R^(2/3) × √S) / n
        sqrt_slope = math.sqrt(channel_slope) if channel_slope > 0 else 0
        flow_capacity = (area * (hydraulic_radius ** (2/3)) * sqrt_slope) / channel_roughness

        # Froude number (determines flow regime)
        g = 9.81
        velocity = flow_capacity / area if area > 0 else 0
        froude_number = velocity / math.sqrt(g * channel_depth) if channel_depth > 0 else 0

        # Flow regime
        if froude_number < 1.0:
            flow_regime = "Subcritical (stable, controlled)"
        elif froude_number == 1.0:
            flow_regime = "Critical"
        else:
            flow_regime = "Supercritical (unstable, fast)"

        return {
            "channel_bottom_width_m": channel_bottom_width,
            "water_depth_m": channel_depth,
            "channel_slope_m_m": channel_slope,
            "channel_slope_percent": channel_slope * 100,
            "cross_section_area_m2": area,
            "wetted_perimeter_m": wetted_perimeter,
            "hydraulic_radius_m": hydraulic_radius,
            "manning_roughness": channel_roughness,
            "flow_velocity_m_s": velocity,
            "flow_capacity_m3_s": flow_capacity,
            "flow_capacity_liters_min": flow_capacity * 60000,
            "froude_number": froude_number,
            "flow_regime": flow_regime,
            "is_stable": froude_number < 1.0
        }

    def dam_mechanics(self, dam_height: float, reservoir_width: float,
                     water_depth: float = None, fluid: str = None) -> Dict[str, float]:
        """
        Analyze dam structural mechanics and safety.

        Hydrostatic force: F = ρ × g × h × A (average pressure × area)

        Args:
            dam_height: Height of dam in meters
            reservoir_width: Width of reservoir/water surface in meters
            water_depth: Current water depth (default = dam_height)
            fluid: Fluid type

        Returns:
            Dam safety analysis and forces

        Reference: Q21:78 - Water systems and structures
        """
        if fluid is None:
            fluid = self.fluid_default

        if fluid not in self.FLUIDS:
            raise ValueError(f"Fluid '{fluid}' not found")

        f = self.FLUIDS[fluid]
        g = 9.81

        if water_depth is None:
            water_depth = dam_height

        # Water volume
        water_volume = reservoir_width * 100 * water_depth  # Assume 100m length
        water_mass = water_volume * f.density

        # Average pressure (pressure varies linearly from 0 at surface to max at bottom)
        average_pressure = (f.density * g * water_depth) / 2

        # Total hydrostatic force against dam
        dam_face_area = dam_height * 100  # 100m length reference
        total_hydrostatic_force = average_pressure * dam_face_area

        # Resultant force location (center of pressure is at 2/3 depth)
        center_pressure_depth = (2 * water_depth) / 3

        # Overturning moment
        overturning_moment = total_hydrostatic_force * center_pressure_depth

        # Maximum pressure at dam bottom
        max_pressure_bottom = f.density * g * water_depth

        # Safety against sliding (requires friction coefficient ~0.75)
        friction_safety_factor = 0.75 * (dam_mass := 2.4e6) / total_hydrostatic_force if total_hydrostatic_force > 0 else float('inf')

        return {
            "dam_height_m": dam_height,
            "water_depth_m": water_depth,
            "reservoir_width_m": reservoir_width,
            "water_volume_m3": water_volume,
            "water_mass_kg": water_mass,
            "water_mass_tonnes": water_mass / 1000,
            "average_water_pressure_pa": average_pressure,
            "average_water_pressure_bar": average_pressure / 1e5,
            "total_hydrostatic_force_n": total_hydrostatic_force,
            "total_hydrostatic_force_mn": total_hydrostatic_force / 1e6,
            "max_pressure_at_bottom_pa": max_pressure_bottom,
            "max_pressure_at_bottom_bar": max_pressure_bottom / 1e5,
            "center_of_pressure_depth_m": center_pressure_depth,
            "overturning_moment_nm": overturning_moment,
            "sliding_safety_factor": friction_safety_factor,
            "fluid": fluid
        }

    def irrigation_efficiency(self, application_method: str,
                            design_efficiency: float = None) -> Dict[str, float]:
        """
        Assess irrigation water efficiency by method.

        Args:
            application_method: 'flood', 'sprinkler', 'drip', 'subsurface'
            design_efficiency: Custom efficiency (0-1)

        Returns:
            Efficiency analysis and comparison

        Reference: Q25:67 - Balanced resource use (water efficiency)
        """
        efficiency_data = {
            "flood": {
                "typical_efficiency": 0.60,
                "best_efficiency": 0.75,
                "description": "Gravity-driven surface irrigation",
                "water_loss_types": ["Evaporation", "Runoff", "Deep percolation"]
            },
            "sprinkler": {
                "typical_efficiency": 0.75,
                "best_efficiency": 0.85,
                "description": "Overhead spray application",
                "water_loss_types": ["Wind drift", "Evaporation"]
            },
            "drip": {
                "typical_efficiency": 0.85,
                "best_efficiency": 0.95,
                "description": "Low-pressure, localized delivery",
                "water_loss_types": ["Minimal evaporation"]
            },
            "subsurface": {
                "typical_efficiency": 0.80,
                "best_efficiency": 0.90,
                "description": "Underground drip application",
                "water_loss_types": ["None (completely enclosed)"]
            }
        }

        if application_method not in efficiency_data:
            raise ValueError(f"Application method '{application_method}' not recognized")

        method = efficiency_data[application_method]

        if design_efficiency is None:
            efficiency = method["typical_efficiency"]
        else:
            efficiency = min(max(design_efficiency, 0), 1)

        # Water required vs. water used
        water_use_percent = efficiency * 100
        water_loss_percent = (1 - efficiency) * 100

        return {
            "application_method": application_method,
            "description": method["description"],
            "typical_efficiency_percent": method["typical_efficiency"] * 100,
            "best_efficiency_percent": method["best_efficiency"] * 100,
            "design_efficiency_percent": efficiency * 100,
            "water_use_percent": water_use_percent,
            "water_loss_percent": water_loss_percent,
            "major_loss_types": method["water_loss_types"],
            "recommendation": "Excellent" if efficiency >= 0.85 else "Good" if efficiency >= 0.70 else "Acceptable" if efficiency >= 0.60 else "Poor - improvement needed"
        }


def demonstrate_channel_design():
    """Demonstrate open channel irrigation design - Q25:48-49"""
    hydraulics = Hydraulics()

    print("=" * 60)
    print("Q25:48-49 OPEN CHANNEL IRRIGATION DESIGN")
    print("=" * 60)

    result = hydraulics.channel_design(
        channel_bottom_width=2.0,
        channel_depth=1.5,
        channel_slope=0.002,  # 0.2% slope
        channel_roughness=0.035  # Natural earthen channel
    )

    print(f"Channel Width: {result['channel_bottom_width_m']:.1f} m")
    print(f"Water Depth: {result['water_depth_m']:.1f} m")
    print(f"Slope: {result['channel_slope_percent']:.2f}%")
    print(f"Cross-section Area: {result['cross_section_area_m2']:.2f} m²")
    print(f"Flow Velocity: {result['flow_velocity_m_s']:.2f} m/s")
    print(f"Flow Capacity: {result['flow_capacity_m3_s']:.3f} m³/s")
    print(f"Flow Regime: {result['flow_regime']}")
    print(f"Stable Channel: {result['is_stable']}")
    print()


def demonstrate_water_pressure():
    """Demonstrate water pressure at depth - Q2:164"""
    hydraulics = Hydraulics()

    print("=" * 60)
    print("Q2:164 WATER PRESSURE AT DEPTH")
    print("=" * 60)

    depth = 10.0  # 10 meters
    result = hydraulics.water_pressure(depth=depth)

    print(f"Depth: {result['depth_m']:.1f} m")
    print(f"Gauge Pressure: {result['gauge_pressure_bar']:.2f} bar")
    print(f"Absolute Pressure: {result['absolute_pressure_bar']:.2f} bar")
    print(f"Equivalent Water Column: {result['pressure_equivalent_water_column_m']:.1f} m")
    print()


if __name__ == "__main__":
    demonstrate_water_pressure()
    demonstrate_channel_design()
