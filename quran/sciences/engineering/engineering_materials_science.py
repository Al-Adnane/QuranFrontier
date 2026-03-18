"""
Engineering Materials Science Module - Quranic Principles
=========================================================
Implements material science from Quranic metallurgy examples.

Quranic References:
- Q34:10-13: Brass vessels (Qiṣṭar = قِسْطَر) and basins (Qidūr = قِدُور)
- Q18:96: Molten copper (Qitir = قِطِر)
- Q57:25: Iron (Hadid = الحديد)
- Q21:80: Coats of mail (Sawābīgh = سوابغ)

This module covers metallurgical principles, alloy composition, thermal
and mechanical properties of materials.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
import math


@dataclass
class MetalProperty:
    """Metal property specification"""
    element: str
    atomic_number: int
    density: float  # g/cm³
    melting_point: float  # °C
    boiling_point: float  # °C
    youngs_modulus: float  # GPa
    thermal_conductivity: float  # W/m·K
    electrical_conductivity: float  # % IACS
    hardness_mohs: float


class MaterialsScience:
    """
    Materials science based on Quranic metallurgical examples.

    References:
    - Q34:10-13: Brass working
    - Q18:96: Copper metallurgy
    - Q57:25: Iron smelting and working
    """

    # Quranic metals and elements
    METALS: Dict[str, MetalProperty] = {
        "copper": MetalProperty(
            element="Cu",
            atomic_number=29,
            density=8.96,  # g/cm³
            melting_point=1084.6,  # °C
            boiling_point=2562,
            youngs_modulus=130.0,  # GPa
            thermal_conductivity=385.0,  # W/m·K (best thermal conductor after silver)
            electrical_conductivity=97.0,  # % IACS (International Annealed Copper Standard)
            hardness_mohs=2.5
        ),
        "zinc": MetalProperty(
            element="Zn",
            atomic_number=30,
            density=7.14,
            melting_point=419.5,
            boiling_point=907,
            youngs_modulus=108.0,
            thermal_conductivity=116.0,
            electrical_conductivity=25.0,
            hardness_mohs=2.5
        ),
        "iron": MetalProperty(
            element="Fe",
            atomic_number=26,
            density=7.87,
            melting_point=1538.0,
            boiling_point=2862,
            youngs_modulus=210.0,
            thermal_conductivity=80.0,
            electrical_conductivity=14.0,
            hardness_mohs=4.0
        ),
        "lead": MetalProperty(
            element="Pb",
            atomic_number=82,
            density=11.34,
            melting_point=327.5,
            boiling_point=1749,
            youngs_modulus=16.0,
            thermal_conductivity=35.0,
            electrical_conductivity=7.0,
            hardness_mohs=1.5
        ),
        "tin": MetalProperty(
            element="Sn",
            atomic_number=50,
            density=7.29,
            melting_point=231.9,
            boiling_point=2602,
            youngs_modulus=47.0,
            thermal_conductivity=66.0,
            electrical_conductivity=9.0,
            hardness_mohs=1.5
        ),
        "silver": MetalProperty(
            element="Ag",
            atomic_number=47,
            density=10.49,
            melting_point=961.8,
            boiling_point=2162,
            youngs_modulus=83.0,
            thermal_conductivity=429.0,
            electrical_conductivity=106.0,
            hardness_mohs=2.5
        )
    }

    # Alloy specifications (Quranic context)
    ALLOYS: Dict[str, Dict] = {
        "brass": {
            "description": "Copper-Zinc alloy (Q34:10-13)",
            "base": "copper",
            "typical_composition": {"copper": 70.0, "zinc": 30.0},
            "density": 8.47,  # g/cm³
            "melting_point": 930.0,  # °C
            "yield_strength": 200.0,  # MPa
            "tensile_strength": 300.0,  # MPa
            "thermal_conductivity": 110.0,  # W/m·K
            "applications": ["Vessels (Qiṣṭar)", "Basins (Qidūr)", "Decorative items"]
        },
        "bronze": {
            "description": "Copper-Tin alloy",
            "base": "copper",
            "typical_composition": {"copper": 88.0, "tin": 12.0},
            "density": 8.73,
            "melting_point": 1050.0,
            "yield_strength": 250.0,
            "tensile_strength": 350.0,
            "thermal_conductivity": 50.0,
            "applications": ["Tools", "Weapons", "Decorative items"]
        },
        "steel": {
            "description": "Iron-Carbon alloy (Q57:25)",
            "base": "iron",
            "typical_composition": {"iron": 98.5, "carbon": 1.0, "manganese": 0.5},
            "density": 7.85,
            "melting_point": 1500.0,
            "yield_strength": 250.0,
            "tensile_strength": 400.0,
            "thermal_conductivity": 50.0,
            "applications": ["Coats of mail (Sawābīgh)", "Swords", "Armor"]
        },
        "copper_lead": {
            "description": "Copper-Lead mixture (Q18:96)",
            "base": "copper",
            "typical_composition": {"copper": 80.0, "lead": 20.0},
            "density": 9.48,
            "melting_point": 800.0,
            "yield_strength": 180.0,
            "tensile_strength": 250.0,
            "thermal_conductivity": 140.0,
            "applications": ["Molten copper casting", "Structural reinforcement"]
        }
    }

    def __init__(self):
        """Initialize materials science framework"""
        self.material_tests = {}

    def material_properties(self, material_name: str) -> Dict:
        """
        Retrieve comprehensive material properties.

        Args:
            material_name: Name of metal or alloy

        Returns:
            Dictionary with complete material specifications

        Reference: Q34:10-13 - Brass vessel properties
        """
        if material_name in self.METALS:
            metal = self.METALS[material_name]
            return {
                "type": "Element",
                "element": metal.element,
                "atomic_number": metal.atomic_number,
                "density_g_cm3": metal.density,
                "density_kg_m3": metal.density * 1000,
                "melting_point_c": metal.melting_point,
                "boiling_point_c": metal.boiling_point,
                "youngs_modulus_gpa": metal.youngs_modulus,
                "thermal_conductivity_w_mk": metal.thermal_conductivity,
                "electrical_conductivity_percent_iacs": metal.electrical_conductivity,
                "hardness_mohs": metal.hardness_mohs,
                "ductility": "High" if metal.hardness_mohs < 3 else "Medium"
            }
        elif material_name in self.ALLOYS:
            alloy = self.ALLOYS[material_name]
            return {
                "type": "Alloy",
                "description": alloy["description"],
                "composition": alloy["typical_composition"],
                "base_metal": alloy["base"],
                "density_g_cm3": alloy["density"],
                "density_kg_m3": alloy["density"] * 1000,
                "melting_point_c": alloy["melting_point"],
                "yield_strength_mpa": alloy["yield_strength"],
                "tensile_strength_mpa": alloy["tensile_strength"],
                "thermal_conductivity_w_mk": alloy["thermal_conductivity"],
                "applications": alloy["applications"]
            }
        else:
            raise ValueError(f"Material '{material_name}' not found in library")

    def alloy_composition(self, base_metal: str, additives: Dict[str, float]) -> Dict:
        """
        Calculate alloy composition and properties.

        Args:
            base_metal: Base metal name
            additives: Dictionary of {additive_metal: percentage}

        Returns:
            Alloy composition and estimated properties

        Reference: Q34:10-13 - Brass composition (copper + zinc)
        """
        if base_metal not in self.METALS:
            raise ValueError(f"Base metal '{base_metal}' not found")

        base = self.METALS[base_metal]

        # Verify composition percentages sum to 100
        total_percent = 100.0  # Base is 100% - additives
        for metal, percentage in additives.items():
            if metal not in self.METALS:
                raise ValueError(f"Additive metal '{metal}' not found")
            total_percent -= percentage

        if total_percent < 0:
            raise ValueError("Additive percentages exceed 100%")

        # Calculate composite properties (simplified mixture rule)
        composite_density = base.density * (total_percent / 100.0)
        composite_thermal_conductivity = base.thermal_conductivity * (total_percent / 100.0)
        composite_youngs_modulus = base.youngs_modulus * (total_percent / 100.0)

        for metal, percentage in additives.items():
            additive = self.METALS[metal]
            composite_density += additive.density * (percentage / 100.0)
            composite_thermal_conductivity += additive.thermal_conductivity * (percentage / 100.0)
            composite_youngs_modulus += additive.youngs_modulus * (percentage / 100.0)

        # Melting point shift (simplified)
        melting_point_base = base.melting_point
        for metal, percentage in additives.items():
            additive = self.METALS[metal]
            # Weighted average with eutectic consideration
            melting_point_base = (melting_point_base * (total_percent / 100.0) +
                                 additive.melting_point * (percentage / 100.0))

        composition = {"base_metal": base_metal}
        composition.update(additives)

        return {
            "composition_percent": composition,
            "estimated_density_g_cm3": round(composite_density, 2),
            "estimated_density_kg_m3": round(composite_density * 1000, 2),
            "estimated_melting_point_c": round(melting_point_base, 1),
            "estimated_youngs_modulus_gpa": round(composite_youngs_modulus, 1),
            "estimated_thermal_conductivity_w_mk": round(composite_thermal_conductivity, 1),
            "notes": f"Alloy of {base_metal.title()} with additives"
        }

    def thermal_properties(self, material_name: str, temperature: float) -> Dict:
        """
        Calculate thermal properties at given temperature.

        Args:
            material_name: Material name
            temperature: Temperature in °C

        Returns:
            Temperature-dependent properties

        Reference: Q18:96 - Molten copper thermal properties
        """
        if material_name not in self.METALS and material_name not in self.ALLOYS:
            raise ValueError(f"Material '{material_name}' not found")

        if material_name in self.METALS:
            mat = self.METALS[material_name]
            melting_point = mat.melting_point
            thermal_cond = mat.thermal_conductivity
        else:
            alloy = self.ALLOYS[material_name]
            melting_point = alloy["melting_point"]
            thermal_cond = alloy["thermal_conductivity"]

        # Thermal conductivity variation with temperature
        # Approximate: decreases ~0.5% per °C for metals
        thermal_cond_adjusted = thermal_cond * (1.0 - 0.005 * (temperature / melting_point))

        # State of matter
        if temperature < 0:
            state = "Solid (below standard temperature)"
        elif temperature < melting_point:
            state = "Solid"
        elif temperature < (melting_point + 200):
            state = "Molten (liquid)"
        else:
            state = "Vapor/Gas"

        # Thermal expansion coefficient (approximate)
        if material_name in self.METALS:
            thermal_expansion = self.METALS[material_name].thermal_conductivity / 1000  # Simplified
        else:
            thermal_expansion = self.ALLOYS[material_name]["thermal_conductivity"] / 1000

        # Linear expansion (ΔL = L₀ × α × ΔT)
        original_length = 1.0  # 1m reference
        length_change_percent = thermal_expansion * temperature * 100

        return {
            "material": material_name,
            "temperature_c": temperature,
            "state_of_matter": state,
            "thermal_conductivity_w_mk": round(thermal_cond_adjusted, 1),
            "thermal_expansion_coeff_per_c": round(thermal_expansion, 2),
            "linear_expansion_percent": round(length_change_percent, 3),
            "is_molten": state == "Molten (liquid)",
            "melting_point_c": melting_point,
            "temperature_above_melt": round(temperature - melting_point, 1)
        }

    def mechanical_testing(self, material_name: str) -> Dict:
        """
        Mechanical property testing results.

        Args:
            material_name: Material to test

        Returns:
            Mechanical properties (hardness, ductility, brittleness)

        Reference: Q21:80 - Coats of mail required mechanical testing
        """
        if material_name not in self.METALS and material_name not in self.ALLOYS:
            raise ValueError(f"Material '{material_name}' not found")

        if material_name in self.METALS:
            mat = self.METALS[material_name]
            hardness = mat.hardness_mohs
            youngs_modulus = mat.youngs_modulus
            density = mat.density
        else:
            alloy = self.ALLOYS[material_name]
            base = self.METALS[alloy["base"]]
            hardness = base.hardness_mohs * 1.1  # Alloys typically harder
            youngs_modulus = alloy["tensile_strength"] / 300  # Approximate
            density = alloy["density"]

        # Ductility assessment (inverse of hardness)
        if hardness < 2:
            ductility = "Very high (easily deformable)"
        elif hardness < 3:
            ductility = "High (good for working)"
        elif hardness < 4:
            ductility = "Moderate"
        else:
            ductility = "Low (brittle)"

        # Brittleness (hardness to density ratio)
        brittleness_index = hardness / (density / 8)

        if brittleness_index < 0.5:
            brittleness = "Low (ductile)"
        elif brittleness_index < 1.0:
            brittleness = "Moderate"
        else:
            brittleness = "High (brittle)"

        # Malleability (ability to be hammered into sheets)
        if ductility.startswith("Very high") or ductility.startswith("High"):
            malleability = "Excellent - suitable for sheet formation"
        elif ductility.startswith("Moderate"):
            malleability = "Good - can be worked with heat"
        else:
            malleability = "Poor - brittle"

        return {
            "material": material_name,
            "hardness_mohs_scale": round(hardness, 1),
            "ductility": ductility,
            "brittleness": brittleness,
            "brittleness_index": round(brittleness_index, 2),
            "malleability": malleability,
            "youngs_modulus_gpa": round(youngs_modulus, 1),
            "workability": "High" if ductility.startswith("Very high") or ductility.startswith("High") else "Moderate" if ductility.startswith("Moderate") else "Low"
        }

    def corrosion_resistance(self, material_name: str, environment: str) -> Dict:
        """
        Assess corrosion resistance in different environments.

        Args:
            material_name: Material to assess
            environment: 'atmospheric', 'marine', 'acidic', 'alkaline', 'moisture'

        Returns:
            Corrosion resistance assessment

        Reference: Q34:10-13 - Brass vessel durability
        """
        if material_name not in self.METALS and material_name not in self.ALLOYS:
            raise ValueError(f"Material '{material_name}' not found")

        # Corrosion resistance ratings
        corrosion_data = {
            "copper": {
                "atmospheric": 8,
                "marine": 6,
                "acidic": 3,
                "alkaline": 8,
                "moisture": 7
            },
            "zinc": {
                "atmospheric": 7,
                "marine": 5,
                "acidic": 2,
                "alkaline": 3,
                "moisture": 6
            },
            "iron": {
                "atmospheric": 3,
                "marine": 1,
                "acidic": 1,
                "alkaline": 5,
                "moisture": 2
            },
            "lead": {
                "atmospheric": 8,
                "marine": 7,
                "acidic": 3,
                "alkaline": 6,
                "moisture": 8
            },
            "tin": {
                "atmospheric": 9,
                "marine": 8,
                "acidic": 5,
                "alkaline": 7,
                "moisture": 8
            },
            "silver": {
                "atmospheric": 7,
                "marine": 6,
                "acidic": 4,
                "alkaline": 8,
                "moisture": 7
            }
        }

        if material_name in self.METALS:
            base_resistance = corrosion_data.get(material_name, {}).get(environment, 5)
        else:
            alloy = self.ALLOYS[material_name]
            base_metal = alloy["base"]
            base_resistance = corrosion_data.get(base_metal, {}).get(environment, 5)

        # Resistance rating (1-10, where 10 is excellent)
        rating_map = {
            1: "Severe corrosion risk",
            2: "High corrosion risk",
            3: "Moderate corrosion risk",
            4: "Significant corrosion possible",
            5: "Fair resistance",
            6: "Good resistance",
            7: "Very good resistance",
            8: "Excellent resistance",
            9: "Superior resistance",
            10: "Outstanding resistance"
        }

        # Surface oxidation tendency
        oxide_forms = {
            "copper": "Cu₂O (reddish) and CuO (black)",
            "zinc": "ZnO (white)",
            "iron": "Fe₂O₃ (red/brown rust)",
            "lead": "PbO (varies with conditions)",
            "tin": "SnO₂ (white)",
            "silver": "Ag₂S (black tarnish)"
        }

        return {
            "material": material_name,
            "environment": environment,
            "corrosion_rating": base_resistance,
            "resistance_description": rating_map.get(base_resistance, "Unknown"),
            "oxide_formation": oxide_forms.get(material_name, "Unknown"),
            "recommendation": "Use as-is" if base_resistance >= 7 else "Apply protective coating" if base_resistance >= 4 else "Not recommended without protection"
        }

    def brass_analysis(self, copper_percent: float = 70.0,
                      zinc_percent: float = 30.0) -> Dict:
        """
        Detailed brass analysis - Q34:10-13 (brass vessels).

        Reference: Q34:10-13
        "And We granted to Dāwūd (Al-Qisṭir - brass vessels) and (Qidūr - basins)"

        Args:
            copper_percent: Copper percentage
            zinc_percent: Zinc percentage

        Returns:
            Brass composition and properties analysis
        """
        if copper_percent + zinc_percent != 100.0:
            raise ValueError("Copper and zinc percentages must sum to 100")

        # Brass properties vary with composition
        # Higher copper: more ductile, reddish
        # Higher zinc: harder, more yellow

        brass_type = "Red brass" if copper_percent >= 80 else "Yellow brass" if copper_percent >= 65 else "High zinc brass"

        alloy_result = self.alloy_composition("copper", {"zinc": zinc_percent})

        # Additional brass-specific properties
        machinability = 9 if copper_percent >= 60 else 6  # Brass is highly machinable
        castability = 8 if copper_percent <= 75 else 6  # Good for casting
        formability = 7 if copper_percent >= 70 else 5  # Can be formed/worked

        return {
            "composition": {
                "copper_percent": copper_percent,
                "zinc_percent": zinc_percent
            },
            "brass_type": brass_type,
            "color": "Reddish" if copper_percent >= 80 else "Golden" if copper_percent >= 70 else "Silvery-yellow",
            "estimated_properties": alloy_result,
            "workability": {
                "machinability_rating": machinability,
                "castability_rating": castability,
                "formability_rating": formability
            },
            "historical_application": "Q34:10-13 - Vessels (Qisṭar) and basins (Qidūr) for storage and service",
            "corrosion_in_moisture": self.corrosion_resistance("brass", "moisture")
        }


def demonstrate_brass_vessels():
    """Demonstrate Q34:10-13 brass vessel analysis"""
    science = MaterialsScience()

    print("=" * 60)
    print("Q34:10-13 BRASS VESSEL ANALYSIS")
    print("=" * 60)

    brass = science.brass_analysis(copper_percent=70.0, zinc_percent=30.0)
    print(f"Brass Type: {brass['brass_type']}")
    print(f"Composition: Cu {brass['composition']['copper_percent']}% + Zn {brass['composition']['zinc_percent']}%")
    print(f"Color: {brass['color']}")
    print(f"Density: {brass['estimated_properties']['estimated_density_g_cm3']} g/cm³")
    print(f"Melting Point: {brass['estimated_properties']['estimated_melting_point_c']:.1f}°C")
    print(f"Machinability: {brass['workability']['machinability_rating']}/10")
    print(f"Application: {brass['historical_application']}")
    print()


def demonstrate_molten_copper():
    """Demonstrate Q18:96 molten copper properties"""
    science = MaterialsScience()

    print("=" * 60)
    print("Q18:96 MOLTEN COPPER PROPERTIES")
    print("=" * 60)

    thermal = science.thermal_properties("copper", temperature=1100.0)
    print(f"Temperature: {thermal['temperature_c']}°C")
    print(f"State: {thermal['state_of_matter']}")
    print(f"Melting Point: {thermal['melting_point_c']}°C")
    print(f"Degrees Above Melt: {thermal['temperature_above_melt']}°C")
    print(f"Thermal Conductivity: {thermal['thermal_conductivity_w_mk']} W/m·K")
    print(f"Is Molten: {thermal['is_molten']}")
    print()


if __name__ == "__main__":
    demonstrate_brass_vessels()
    demonstrate_molten_copper()
