"""
Engineering Structural Analysis Module - Quranic Principles
============================================================
Implements structural integrity principles from the Quran.

Quranic References:
- Q27:44: Glass floor (Qasf - قصف) displays supreme structural engineering
- Q18:95: Wall building with lead and molten copper demonstrates strength principles
- Q22:65: Structure/edifice (البنيان) and its integrity

This module applies classical mechanics and material science to Quranic
structural engineering examples.
"""

from dataclasses import dataclass
from typing import Dict, Tuple, Optional
import math


@dataclass
class Material:
    """Material properties class"""
    name: str
    youngs_modulus: float  # GPa
    yield_strength: float  # MPa
    density: float  # kg/m³
    poisson_ratio: float
    thermal_expansion: float  # 1/K


class StructuralAnalysis:
    """
    Structural analysis based on Quranic engineering principles.

    References:
    - Q27:44: Glass floor engineering
    - Q18:95: Wall construction with metal reinforcement
    """

    # Material library from Quranic metals and substances
    MATERIALS: Dict[str, Material] = {
        "glass": Material(
            name="glass",
            youngs_modulus=70.0,  # GPa (typical silicate glass)
            yield_strength=500.0,  # MPa (practical limit)
            density=2500.0,  # kg/m³
            poisson_ratio=0.25,
            thermal_expansion=9.0e-6
        ),
        "steel": Material(
            name="steel",
            youngs_modulus=210.0,  # GPa
            yield_strength=250.0,  # MPa (mild steel)
            density=7850.0,  # kg/m³
            poisson_ratio=0.30,
            thermal_expansion=12.0e-6
        ),
        "concrete": Material(
            name="concrete",
            youngs_modulus=30.0,  # GPa
            yield_strength=25.0,  # MPa (compressive)
            density=2400.0,  # kg/m³
            poisson_ratio=0.15,
            thermal_expansion=10.0e-6
        ),
        "copper": Material(
            name="copper",
            youngs_modulus=130.0,  # GPa
            yield_strength=200.0,  # MPa
            density=8960.0,  # kg/m³
            poisson_ratio=0.34,
            thermal_expansion=16.5e-6
        ),
        "stone": Material(
            name="stone",
            youngs_modulus=50.0,  # GPa (limestone)
            yield_strength=100.0,  # MPa
            density=2700.0,  # kg/m³
            poisson_ratio=0.20,
            thermal_expansion=8.0e-6
        )
    }

    def __init__(self):
        """Initialize structural analysis framework"""
        self.analysis_results = {}

    def stress_strain_analysis(self, material: str, force: float,
                               area: float) -> Dict[str, float]:
        """
        Perform stress-strain analysis using Hooke's Law.

        Stress (σ) = Force / Area
        Strain (ε) = Stress / Young's Modulus

        Args:
            material: Material name from MATERIALS library
            force: Applied force in Newtons
            area: Cross-sectional area in m²

        Returns:
            Dictionary with stress, strain, and elastic modulus

        Reference: Q27:44 - Glass floor under load
        """
        if material not in self.MATERIALS:
            raise ValueError(f"Material '{material}' not found in library")

        mat = self.MATERIALS[material]

        # Stress calculation (Pa)
        stress = force / area

        # Strain calculation (dimensionless)
        youngs_modulus_pa = mat.youngs_modulus * 1e9  # Convert GPa to Pa
        strain = stress / youngs_modulus_pa

        return {
            "stress_mpa": stress / 1e6,
            "strain": strain,
            "stress_percentage": (stress / (mat.yield_strength * 1e6)) * 100,
            "material": material,
            "force_n": force,
            "area_m2": area
        }

    def deflection_calculation(self, beam_type: str, length: float,
                              force: float, material: str,
                              moment_of_inertia: float) -> Dict[str, float]:
        """
        Calculate beam deflection under load.

        For simply supported beam with central load:
        Δ = (F * L³) / (48 * E * I)

        Args:
            beam_type: 'simply_supported', 'cantilever', 'fixed'
            length: Beam length in meters
            force: Applied force in Newtons
            material: Material name
            moment_of_inertia: Second moment of inertia in m⁴

        Returns:
            Dictionary with deflection and other metrics

        Reference: Q18:95 - Wall stability calculations
        """
        if material not in self.MATERIALS:
            raise ValueError(f"Material '{material}' not found")

        mat = self.MATERIALS[material]
        youngs_modulus_pa = mat.youngs_modulus * 1e9

        # Deflection coefficients for different support conditions
        coefficients = {
            "simply_supported": 48,
            "cantilever": 3,
            "fixed": 384
        }

        if beam_type not in coefficients:
            raise ValueError(f"Beam type '{beam_type}' not supported")

        coeff = coefficients[beam_type]

        # Deflection calculation (m)
        deflection = (force * (length ** 3)) / (coeff * youngs_modulus_pa * moment_of_inertia)

        # Deflection ratio (typically L/240 to L/360 for safe design)
        deflection_ratio = length / deflection if deflection != 0 else float('inf')

        return {
            "deflection_mm": deflection * 1000,
            "deflection_ratio": deflection_ratio,
            "beam_type": beam_type,
            "length_m": length,
            "force_n": force,
            "is_safe": deflection_ratio > 240  # Safe if ratio > 240
        }

    def safety_factor(self, actual_stress: float,
                     yield_strength: float) -> Dict[str, float]:
        """
        Calculate safety factor for structural design.

        Safety Factor (SF) = Yield Strength / Actual Stress

        Args:
            actual_stress: Actual stress in MPa
            yield_strength: Material yield strength in MPa

        Returns:
            Dictionary with safety metrics

        Reference: Engineering design codes and Quranic principle of structural integrity
        """
        if actual_stress <= 0:
            raise ValueError("Actual stress must be positive")

        safety_factor = yield_strength / actual_stress

        # Design categories
        if safety_factor >= 3.0:
            category = "Excellent - Over-designed"
        elif safety_factor >= 2.0:
            category = "Good - Recommended"
        elif safety_factor >= 1.5:
            category = "Acceptable"
        else:
            category = "Unsafe - Design modification needed"

        return {
            "safety_factor": safety_factor,
            "category": category,
            "actual_stress_mpa": actual_stress,
            "yield_strength_mpa": yield_strength,
            "safety_margin_percent": ((safety_factor - 1.0) / safety_factor) * 100
        }

    def glass_floor_strength(self, thickness: float = 0.025,
                            area: float = 1.0,
                            load: float = 5000.0) -> Dict[str, float]:
        """
        Analyze glass floor strength - Q27:44 (Qasf glass floor).

        "It is a floor of glass" - demonstrates transparency and strength.
        Analyzes typical tempered glass floor specifications.

        Args:
            thickness: Glass thickness in meters (default 25mm)
            area: Floor area per panel in m²
            load: Applied load in Newtons

        Returns:
            Structural analysis results for glass floor

        Reference: Q27:44 "فجعلنا الأرض من تحتها قصفا" - Floor of glass
        """
        glass = self.MATERIALS["glass"]

        # Glass floor specifications
        # Typical tempered glass: 6-12mm thickness for floors
        stress_analysis = self.stress_strain_analysis("glass", load, area)

        # Deflection for glass floor (conservative, thin plate)
        # Using plate deflection formula
        deflection_mm = (load * (area ** 0.5) ** 4) / (65 * glass.youngs_modulus * 1e9 * (thickness ** 3))

        safety = self.safety_factor(
            stress_analysis["stress_mpa"],
            glass.yield_strength
        )

        return {
            "thickness_mm": thickness * 1000,
            "area_m2": area,
            "load_n": load,
            "stress_mpa": stress_analysis["stress_mpa"],
            "deflection_mm": deflection_mm,
            "safety_factor": safety["safety_factor"],
            "is_safe": safety["safety_factor"] >= 2.0,
            "notes": "Q27:44 - Glass floor transparency and strength demonstration",
            "tempered_glass_rating": "Suitable for human traffic" if safety["safety_factor"] >= 2.0 else "Requires reinforcement"
        }

    def wall_stability(self, height: float, base_width: float,
                      material: str, foundation_type: str = "rigid",
                      load_per_height: float = 50000.0) -> Dict[str, float]:
        """
        Analyze wall stability and structural equilibrium.

        Reference: Q18:95 - Wall construction with copper and lead reinforcement
        "Bring me blocks of iron (Qit' min Hadid)"

        Args:
            height: Wall height in meters
            base_width: Wall base width in meters
            material: Wall material name
            foundation_type: 'rigid', 'flexible', 'piled'
            load_per_height: Load per unit height in N/m

        Returns:
            Dictionary with stability analysis

        Reference: Q18:95 - Building with iron and molten copper
        """
        if material not in self.MATERIALS:
            raise ValueError(f"Material '{material}' not found")

        mat = self.MATERIALS[material]

        # Total load on wall
        total_load = load_per_height * height

        # Stress at base
        base_area = base_width * 1.0  # 1m thickness (standard)
        stress_base = total_load / base_area

        # Stability check
        stress_safety = self.safety_factor(stress_base, mat.yield_strength)

        # Slenderness ratio (height/width)
        slenderness_ratio = height / base_width

        # Safe slenderness ratio typically < 15 for masonry
        slenderness_safe = slenderness_ratio < 15

        # Overturning moment check (wind/lateral load assumption)
        lateral_load = total_load * 0.15  # Assume 15% lateral force
        overturning_moment = lateral_load * (height / 2)
        stabilizing_moment = (total_load * base_width) / 2

        stability_ratio = stabilizing_moment / overturning_moment if overturning_moment > 0 else float('inf')

        return {
            "height_m": height,
            "base_width_m": base_width,
            "material": material,
            "total_load_n": total_load,
            "stress_at_base_mpa": stress_base / 1e6,
            "stress_safety_factor": stress_safety["safety_factor"],
            "slenderness_ratio": slenderness_ratio,
            "slenderness_safe": slenderness_safe,
            "stability_ratio": stability_ratio,
            "is_stable": (stress_safety["safety_factor"] >= 2.0) and slenderness_safe and (stability_ratio >= 1.5),
            "notes": "Q18:95 - Iron (Hadid) and molten copper (Qitir) reinforcement",
            "foundation_type": foundation_type
        }

    def material_comparison(self, force: float, area: float) -> Dict[str, Dict]:
        """
        Compare structural performance across materials.

        Args:
            force: Applied force in Newtons
            area: Cross-sectional area in m²

        Returns:
            Comparative analysis for all materials
        """
        comparison = {}

        for material_name in self.MATERIALS.keys():
            analysis = self.stress_strain_analysis(material_name, force, area)
            mat = self.MATERIALS[material_name]
            safety = self.safety_factor(analysis["stress_mpa"], mat.yield_strength)

            comparison[material_name] = {
                "stress_mpa": analysis["stress_mpa"],
                "strain": analysis["strain"],
                "safety_factor": safety["safety_factor"],
                "density_kg_m3": mat.density,
                "specific_strength": (mat.yield_strength * 1e6) / mat.density  # Strength per density
            }

        return comparison


def demonstrate_glass_floor():
    """Demonstrate Q27:44 glass floor analysis"""
    analysis = StructuralAnalysis()

    # Glass floor specifications: 25mm tempered glass, 2m² panel, 10 kN load
    result = analysis.glass_floor_strength(
        thickness=0.025,
        area=2.0,
        load=10000.0
    )

    print("=" * 60)
    print("Q27:44 GLASS FLOOR ANALYSIS")
    print("=" * 60)
    print(f"Thickness: {result['thickness_mm']:.1f} mm")
    print(f"Panel Area: {result['area_m2']:.1f} m²")
    print(f"Applied Load: {result['load_n']:.0f} N ({result['load_n']/9.81:.1f} kg-f)")
    print(f"Stress: {result['stress_mpa']:.2f} MPa")
    print(f"Deflection: {result['deflection_mm']:.4f} mm")
    print(f"Safety Factor: {result['safety_factor']:.2f}")
    print(f"Safe for traffic: {result['is_safe']}")
    print(f"Rating: {result['tempered_glass_rating']}")
    print()


def demonstrate_wall_stability():
    """Demonstrate Q18:95 wall stability analysis"""
    analysis = StructuralAnalysis()

    # Stone wall: 10m high, 1m base width, 50 kN/m distributed load
    result = analysis.wall_stability(
        height=10.0,
        base_width=1.0,
        material="stone",
        load_per_height=50000.0
    )

    print("=" * 60)
    print("Q18:95 WALL STABILITY ANALYSIS")
    print("=" * 60)
    print(f"Height: {result['height_m']:.1f} m")
    print(f"Base Width: {result['base_width_m']:.1f} m")
    print(f"Material: {result['material'].title()}")
    print(f"Stress at Base: {result['stress_at_base_mpa']:.2f} MPa")
    print(f"Safety Factor: {result['stress_safety_factor']:.2f}")
    print(f"Slenderness Ratio: {result['slenderness_ratio']:.1f}")
    print(f"Stability Ratio: {result['stability_ratio']:.2f}")
    print(f"Structure is Stable: {result['is_stable']}")
    print()


if __name__ == "__main__":
    demonstrate_glass_floor()
    demonstrate_wall_stability()
