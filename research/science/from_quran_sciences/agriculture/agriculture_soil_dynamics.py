"""
Agriculture Soil Dynamics Module - Quranic Principles
====================================================
Implements soil science based on Quranic agricultural references.

Quranic References:
- Q16:10-11: "And in the earth are signs for those who have faith. And in your own selves"
  "It is He who sends down water from the sky with which We produce vegetation of every kind"
- Q30:24: "And of His signs is that the earth stands still at His command"
- Q15:19: "And the earth - We have spread it out and made in it firm mountains"
- Q55:10: "In it He has placed firm mountains above it, and He blessed it"

This module covers soil composition, nutrient cycling, organic matter, pH management,
and water retention principles essential for crop production.
"""

from dataclasses import dataclass
from typing import Dict, Tuple, Optional
import math


@dataclass
class SoilLayer:
    """Soil layer specification"""
    name: str
    depth_cm: float
    organic_matter_percent: float
    sand_percent: float
    silt_percent: float
    clay_percent: float
    ph: float
    cation_exchange_capacity: float  # meq/100g


class SoilDynamics:
    """
    Soil science based on Quranic agricultural principles.

    References:
    - Q16:10-11: Water and vegetation from earth
    - Q30:24: Earth's standing - soil structure
    - Q15:19: Spread earth with firm mountains and soil
    """

    # Standard soil texture classification
    TEXTURE_CLASSES = {
        "sand": {"sand": (85, 100), "silt": (0, 15), "clay": (0, 10)},
        "loamy_sand": {"sand": (70, 90), "silt": (0, 30), "clay": (0, 15)},
        "sandy_loam": {"sand": (43, 85), "silt": (0, 50), "clay": (0, 27)},
        "loam": {"sand": (23, 52), "silt": (27, 50), "clay": (7, 27)},
        "silt_loam": {"sand": (0, 27), "silt": (50, 88), "clay": (0, 27)},
        "silt": {"sand": (0, 10), "silt": (88, 100), "clay": (0, 12)},
        "sandy_clay_loam": {"sand": (52, 80), "silt": (0, 28), "clay": (20, 35)},
        "clay_loam": {"sand": (20, 45), "silt": (27, 73), "clay": (20, 40)},
        "silty_clay_loam": {"sand": (0, 27), "silt": (56, 73), "clay": (27, 40)},
        "sandy_clay": {"sand": (52, 100), "silt": (0, 20), "clay": (35, 60)},
        "silty_clay": {"sand": (0, 27), "silt": (40, 73), "clay": (40, 60)},
        "clay": {"sand": (0, 45), "silt": (0, 40), "clay": (40, 100)}
    }

    # Nutrient requirements by crop
    NUTRIENT_REMOVAL = {
        "wheat": {"nitrogen": 25, "phosphorus": 5, "potassium": 15},  # kg/ton grain
        "rice": {"nitrogen": 20, "phosphorus": 4, "potassium": 20},
        "corn": {"nitrogen": 20, "phosphorus": 3, "potassium": 15},
        "date_palm": {"nitrogen": 8, "phosphorus": 2, "potassium": 10},
        "vegetables": {"nitrogen": 100, "phosphorus": 15, "potassium": 100}
    }

    # Organic matter decomposition rates
    DECOMPOSITION = {
        "crop_residue": {"annual_loss_rate": 0.20, "half_life_years": 3.5},
        "manure": {"annual_loss_rate": 0.15, "half_life_years": 4.6},
        "peat": {"annual_loss_rate": 0.02, "half_life_years": 35},
        "compost": {"annual_loss_rate": 0.10, "half_life_years": 7}
    }

    def __init__(self):
        """Initialize soil dynamics framework"""
        self.soil_profiles = {}

    def soil_composition(self, sand_percent: float, silt_percent: float,
                        clay_percent: float) -> Dict:
        """
        Determine soil texture class from particle size distribution.

        Soil texture triangle classification per USDA standards.

        Args:
            sand_percent: Percentage of sand (0.05-2mm diameter)
            silt_percent: Percentage of silt (0.002-0.05mm)
            clay_percent: Percentage of clay (<0.002mm)

        Returns:
            Soil texture classification and properties

        Reference: Q16:10-11 - Earth composition supporting vegetation
        """
        # Verify percentages sum to 100
        total = sand_percent + silt_percent + clay_percent
        if abs(total - 100.0) > 0.1:
            raise ValueError(f"Percentages must sum to 100 (got {total})")

        # Find matching texture class
        matched_texture = None
        for texture_name, ranges in self.TEXTURE_CLASSES.items():
            sand_match = ranges["sand"][0] <= sand_percent <= ranges["sand"][1]
            silt_match = ranges["silt"][0] <= silt_percent <= ranges["silt"][1]
            clay_match = ranges["clay"][0] <= clay_percent <= ranges["clay"][1]

            if sand_match and silt_match and clay_match:
                matched_texture = texture_name
                break

        if not matched_texture:
            # Find closest match
            matched_texture = "loam"  # Default to loam

        # Texture properties
        texture_properties = {
            "sand": {
                "drainage": "Excessive",
                "water_retention": "Poor",
                "workability": "Easy",
                "structure_stability": "Poor",
                "organic_matter_retention": "Low"
            },
            "loamy_sand": {
                "drainage": "Rapid",
                "water_retention": "Low",
                "workability": "Good",
                "structure_stability": "Poor-Fair",
                "organic_matter_retention": "Low"
            },
            "sandy_loam": {
                "drainage": "Rapid",
                "water_retention": "Low",
                "workability": "Good",
                "structure_stability": "Fair",
                "organic_matter_retention": "Low-Moderate"
            },
            "loam": {
                "drainage": "Moderate",
                "water_retention": "Moderate",
                "workability": "Good",
                "structure_stability": "Good",
                "organic_matter_retention": "Moderate"
            },
            "silt_loam": {
                "drainage": "Moderate",
                "water_retention": "Moderate-High",
                "workability": "Good",
                "structure_stability": "Good-Very Good",
                "organic_matter_retention": "Moderate-High"
            },
            "silt": {
                "drainage": "Slow",
                "water_retention": "High",
                "workability": "Difficult",
                "structure_stability": "Fair-Good",
                "organic_matter_retention": "High"
            },
            "sandy_clay_loam": {
                "drainage": "Moderate-Slow",
                "water_retention": "Moderate-High",
                "workability": "Moderate",
                "structure_stability": "Good",
                "organic_matter_retention": "Moderate"
            },
            "clay_loam": {
                "drainage": "Slow",
                "water_retention": "High",
                "workability": "Difficult",
                "structure_stability": "Very Good",
                "organic_matter_retention": "High"
            },
            "silty_clay_loam": {
                "drainage": "Slow",
                "water_retention": "High",
                "workability": "Difficult",
                "structure_stability": "Very Good",
                "organic_matter_retention": "High"
            },
            "sandy_clay": {
                "drainage": "Slow",
                "water_retention": "High",
                "workability": "Very Difficult",
                "structure_stability": "Excellent",
                "organic_matter_retention": "Moderate"
            },
            "silty_clay": {
                "drainage": "Very Slow",
                "water_retention": "Very High",
                "workability": "Very Difficult",
                "structure_stability": "Excellent",
                "organic_matter_retention": "High"
            },
            "clay": {
                "drainage": "Very Slow",
                "water_retention": "Very High",
                "workability": "Very Difficult",
                "structure_stability": "Excellent",
                "organic_matter_retention": "Very High"
            }
        }

        # Density and porosity estimates
        sand_content_fraction = sand_percent / 100
        clay_content_fraction = clay_percent / 100

        # Bulk density (typical range)
        bulk_density = 1.2 + (0.3 * sand_content_fraction) + (0.2 * clay_content_fraction)
        particle_density = 2.65  # g/cm³ (constant for mineral soils)
        total_porosity = (1 - (bulk_density / particle_density)) * 100

        return {
            "sand_percent": sand_percent,
            "silt_percent": silt_percent,
            "clay_percent": clay_percent,
            "texture_class": matched_texture,
            "texture_properties": texture_properties.get(matched_texture, {}),
            "bulk_density_g_cm3": round(bulk_density, 2),
            "particle_density_g_cm3": particle_density,
            "total_porosity_percent": round(total_porosity, 1),
            "suitability": self._assess_soil_suitability(matched_texture)
        }

    def _assess_soil_suitability(self, texture: str) -> Dict:
        """Assess soil suitability for different crops"""
        suitability_map = {
            "sand": {"wheat": 3, "rice": 1, "corn": 3, "date_palm": 5, "vegetables": 2},
            "loamy_sand": {"wheat": 4, "rice": 2, "corn": 4, "date_palm": 5, "vegetables": 3},
            "sandy_loam": {"wheat": 5, "rice": 3, "corn": 5, "date_palm": 5, "vegetables": 4},
            "loam": {"wheat": 5, "rice": 4, "corn": 5, "date_palm": 4, "vegetables": 5},
            "silt_loam": {"wheat": 5, "rice": 5, "corn": 5, "date_palm": 3, "vegetables": 5},
            "silt": {"wheat": 4, "rice": 5, "corn": 4, "date_palm": 2, "vegetables": 4},
            "sandy_clay_loam": {"wheat": 4, "rice": 4, "corn": 4, "date_palm": 4, "vegetables": 4},
            "clay_loam": {"wheat": 4, "rice": 5, "corn": 4, "date_palm": 3, "vegetables": 4},
            "silty_clay_loam": {"wheat": 4, "rice": 5, "corn": 4, "date_palm": 2, "vegetables": 3},
            "sandy_clay": {"wheat": 3, "rice": 4, "corn": 3, "date_palm": 3, "vegetables": 2},
            "silty_clay": {"wheat": 3, "rice": 5, "corn": 3, "date_palm": 2, "vegetables": 2},
            "clay": {"wheat": 2, "rice": 5, "corn": 2, "date_palm": 1, "vegetables": 1}
        }

        suitability = suitability_map.get(texture, {})

        return {
            "wheat": suitability.get("wheat", 3),
            "rice": suitability.get("rice", 3),
            "corn": suitability.get("corn", 3),
            "date_palm": suitability.get("date_palm", 3),
            "vegetables": suitability.get("vegetables", 3)
        }

    def nutrient_cycling(self, nitrogen_mg_kg: float, phosphorus_mg_kg: float,
                        potassium_mg_kg: float, organic_matter_percent: float = 2.0) -> Dict:
        """
        Analyze nutrient availability and cycling.

        NPK = Nitrogen, Phosphorus, Potassium (primary macronutrients)

        Args:
            nitrogen_mg_kg: Available nitrogen in soil (mg/kg)
            phosphorus_mg_kg: Available phosphorus
            potassium_mg_kg: Available potassium
            organic_matter_percent: Soil organic matter %

        Returns:
            Nutrient status and recommendations

        Reference: Q16:10-11 - Earth's ability to sustain vegetation
        """
        # Nutrient status interpretation (typical values)
        n_status = self._nutrient_rating(nitrogen_mg_kg, "nitrogen")
        p_status = self._nutrient_rating(phosphorus_mg_kg, "phosphorus")
        k_status = self._nutrient_rating(potassium_mg_kg, "potassium")

        # Nutrient availability from organic matter (rough estimate)
        # Typically 10-20 kg N released per 1% organic matter per year
        n_from_om = organic_matter_percent * 10  # kg/ha/year

        # Nutrient ratios (N:P:K for balanced fertility)
        ideal_n = 150  # mg/kg (moderate level)
        ideal_p = 25   # mg/kg
        ideal_k = 150  # mg/kg

        n_ratio = nitrogen_mg_kg / ideal_n if ideal_n > 0 else 0
        p_ratio = phosphorus_mg_kg / ideal_p if ideal_p > 0 else 0
        k_ratio = potassium_mg_kg / ideal_k if ideal_k > 0 else 0

        # Overall nutrient status
        avg_ratio = (n_ratio + p_ratio + k_ratio) / 3
        if avg_ratio > 1.5:
            fertility_status = "Excessive - risk of leaching"
        elif avg_ratio > 1.0:
            fertility_status = "High - optimal for most crops"
        elif avg_ratio > 0.7:
            fertility_status = "Moderate - acceptable"
        elif avg_ratio > 0.4:
            fertility_status = "Low - fertilization recommended"
        else:
            fertility_status = "Very Low - significant amendment needed"

        # Limiting factor
        limiting_factor = "Nitrogen" if n_ratio < p_ratio and n_ratio < k_ratio else \
                         "Phosphorus" if p_ratio < n_ratio and p_ratio < k_ratio else \
                         "Potassium" if k_ratio < n_ratio and k_ratio < p_ratio else \
                         "Balanced"

        return {
            "nitrogen_mg_kg": nitrogen_mg_kg,
            "nitrogen_status": n_status,
            "nitrogen_from_om_kg_ha_yr": round(n_from_om, 1),
            "phosphorus_mg_kg": phosphorus_mg_kg,
            "phosphorus_status": p_status,
            "potassium_mg_kg": potassium_mg_kg,
            "potassium_status": k_status,
            "organic_matter_percent": organic_matter_percent,
            "npk_ratios": {
                "n_ratio": round(n_ratio, 2),
                "p_ratio": round(p_ratio, 2),
                "k_ratio": round(k_ratio, 2)
            },
            "overall_fertility": fertility_status,
            "limiting_nutrient": limiting_factor
        }

    def _nutrient_rating(self, concentration: float, nutrient: str) -> str:
        """Rate nutrient concentration as deficient/low/moderate/high/excessive"""
        rating_ranges = {
            "nitrogen": {
                "deficient": (0, 10),
                "low": (10, 25),
                "moderate": (25, 50),
                "high": (50, 100),
                "excessive": (100, float('inf'))
            },
            "phosphorus": {
                "deficient": (0, 5),
                "low": (5, 10),
                "moderate": (10, 25),
                "high": (25, 50),
                "excessive": (50, float('inf'))
            },
            "potassium": {
                "deficient": (0, 40),
                "low": (40, 80),
                "moderate": (80, 150),
                "high": (150, 300),
                "excessive": (300, float('inf'))
            }
        }

        ranges = rating_ranges.get(nutrient, {})
        for status, (low, high) in ranges.items():
            if low <= concentration < high:
                return status.capitalize()

        return "Unknown"

    def organic_matter_decomposition(self, initial_om_percent: float,
                                    om_source: str = "crop_residue",
                                    years: float = 1.0) -> Dict:
        """
        Calculate organic matter decomposition over time.

        Uses exponential decay model:
        OM(t) = OM₀ × e^(-k×t)
        Where k = ln(2) / half_life

        Args:
            initial_om_percent: Starting organic matter percentage
            om_source: Type of organic matter
            years: Time period in years

        Returns:
            Decomposition analysis and resulting OM level

        Reference: Q16:10-11 - Organic matter sustaining vegetation
        """
        if om_source not in self.DECOMPOSITION:
            raise ValueError(f"Unknown OM source: {om_source}")

        decomp = self.DECOMPOSITION[om_source]
        annual_loss = decomp["annual_loss_rate"]
        half_life = decomp["half_life_years"]

        # Decay constant (k = ln(2) / half_life)
        k = math.log(2) / half_life

        # Exponential decay
        final_om = initial_om_percent * math.exp(-k * years)

        # Annual loss calculation
        om_lost_percent = initial_om_percent - final_om
        om_lost_annually = om_lost_percent / years if years > 0 else 0

        # Carbon content (OM ≈ 58% carbon)
        initial_carbon = initial_om_percent * 0.58
        final_carbon = final_om * 0.58
        carbon_lost = initial_carbon - final_carbon

        # Humus formation (stable fraction, typically 20% of OM)
        humus_formed = om_lost_percent * 0.20
        remaining_humus = (initial_om_percent * 0.30) + humus_formed  # Existing + new

        return {
            "om_source": om_source,
            "initial_om_percent": initial_om_percent,
            "years": years,
            "final_om_percent": round(final_om, 2),
            "om_remaining_percent": round(final_om / initial_om_percent * 100, 1) if initial_om_percent > 0 else 0,
            "om_lost_percent": round(om_lost_percent, 2),
            "om_lost_annually_percent": round(om_lost_annually, 3),
            "carbon_lost_mg_kg": round(carbon_lost * 10000, 0),
            "half_life_years": half_life,
            "humus_formed_percent": round(humus_formed, 2),
            "stable_humus_percent": round(remaining_humus, 2),
            "decomposition_rate": f"{annual_loss*100:.1f}% per year"
        }

    def soil_ph_buffer_system(self, initial_ph: float, acidic_input: float = 0,
                             alkaline_input: float = 0, clay_percent: float = 20,
                             om_percent: float = 2.0) -> Dict:
        """
        Analyze soil pH and buffering capacity.

        Buffering capacity depends on clay and organic matter.
        Buffer capacity = (clay % / 10) + (OM % × 2)

        Args:
            initial_ph: Current soil pH
            acidic_input: Addition of acidic material (H+ equivalents)
            alkaline_input: Addition of alkaline material (OH- equivalents)
            clay_percent: Soil clay content
            om_percent: Soil organic matter percent

        Returns:
            pH analysis and buffer capacity

        Reference: Q30:24 - Earth's stability and structure
        """
        # Buffer capacity (meq/100g per pH unit)
        buffer_capacity = (clay_percent / 10) + (om_percent * 2)

        # pH change from inputs
        net_input = alkaline_input - acidic_input
        ph_change = -net_input / (buffer_capacity + 0.1) if buffer_capacity > 0 else 0

        # New pH
        final_ph = initial_ph + ph_change
        final_ph = max(3.5, min(9.5, final_ph))  # Cap between 3.5-9.5

        # pH interpretation
        if final_ph < 5.5:
            condition = "Acidic - may limit nutrient availability"
        elif final_ph < 6.0:
            condition = "Slightly acidic - good for most crops"
        elif final_ph < 7.5:
            condition = "Neutral to slightly alkaline - optimal"
        elif final_ph < 8.5:
            condition = "Alkaline - may cause micronutrient deficiency"
        else:
            condition = "Highly alkaline - significant nutrient stress"

        # CEC (Cation Exchange Capacity) relationship to pH
        cec = (clay_percent / 10) * 15 + (om_percent * 20)  # meq/100g

        # Base saturation (typically 80-100% for neutral soils)
        base_saturation = max(10, min(100, 80 + (final_ph - 6.5) * 5))

        return {
            "initial_ph": initial_ph,
            "final_ph": round(final_ph, 2),
            "ph_change": round(ph_change, 2),
            "ph_condition": condition,
            "buffer_capacity_meq_100g_ph_unit": round(buffer_capacity, 2),
            "cation_exchange_capacity_meq_100g": round(cec, 1),
            "base_saturation_percent": round(base_saturation, 1),
            "lime_requirement_recommendation": self._lime_recommendation(final_ph),
            "nutrient_availability": self._nutrient_availability_by_ph(final_ph)
        }

    def _lime_recommendation(self, ph: float) -> str:
        """Recommend lime or sulfur based on pH"""
        if ph < 5.5:
            return f"Add lime to raise pH (current {ph:.1f}, target 6.5)"
        elif ph < 6.0:
            return f"Consider light lime application (current {ph:.1f})"
        elif ph < 7.5:
            return "No amendment needed - optimal pH"
        else:
            return f"Consider sulfur to lower pH (current {ph:.1f})"

    def _nutrient_availability_by_ph(self, ph: float) -> Dict[str, str]:
        """Nutrient availability at different pH levels"""
        return {
            "nitrogen": "High" if 6.0 <= ph <= 8.0 else "Low" if ph < 5.5 else "Moderate",
            "phosphorus": "High" if 6.0 <= ph <= 7.5 else "Low",
            "potassium": "High" if 6.0 <= ph <= 8.0 else "Moderate",
            "calcium": "Low" if ph < 6.5 else "High",
            "magnesium": "Low" if ph < 6.0 else "High" if ph < 8.0 else "Moderate",
            "sulfur": "High" if pH < 6.0 else "Moderate",
            "iron": "High" if ph < 6.0 else "Low",
            "manganese": "High" if ph < 6.0 else "Low",
            "copper": "Moderate" if 5.5 <= ph <= 8.0 else "Low",
            "zinc": "High" if ph < 6.5 else "Low" if ph > 7.5 else "Moderate",
            "boron": "High" if 6.0 <= ph <= 8.0 else "Low"
        }

    def soil_water_holding_capacity(self, sand_percent: float, silt_percent: float,
                                   clay_percent: float, om_percent: float = 2.0) -> Dict:
        """
        Calculate soil water holding capacity (WHC).

        WHC depends on texture (clay content) and organic matter.
        OM increases WHC by approximately 20% per percentage point.

        Args:
            sand_percent: Sand percentage
            silt_percent: Silt percentage
            clay_percent: Clay percentage
            om_percent: Organic matter percentage

        Returns:
            Water holding capacity analysis

        Reference: Q2:164 - Water sustaining crops
        """
        # Base WHC by texture (field capacity - wilting point)
        base_whc = {
            "sand": 0.08,
            "loamy_sand": 0.12,
            "sandy_loam": 0.15,
            "loam": 0.20,
            "silt_loam": 0.25,
            "silt": 0.27,
            "sandy_clay_loam": 0.20,
            "clay_loam": 0.24,
            "silty_clay_loam": 0.27,
            "sandy_clay": 0.21,
            "silty_clay": 0.29,
            "clay": 0.35
        }

        # Determine texture class
        texture = "loam"  # Default
        for t_name, ranges in {
            "sand": {"sand": (85, 100), "silt": (0, 15), "clay": (0, 10)},
            "loam": {"sand": (23, 52), "silt": (27, 50), "clay": (7, 27)},
            "clay": {"sand": (0, 45), "silt": (0, 40), "clay": (40, 100)}
        }.items():
            if (ranges["sand"][0] <= sand_percent <= ranges["sand"][1] and
                ranges["silt"][0] <= silt_percent <= ranges["silt"][1] and
                ranges["clay"][0] <= clay_percent <= ranges["clay"][1]):
                texture = t_name
                break

        # Base WHC
        whc_base = base_whc.get(texture, 0.20)

        # Organic matter effect (increases WHC)
        om_factor = 1.0 + (om_percent * 0.20)
        whc_total = whc_base * om_factor

        # Water availability for crops
        # Available water = WHC - hygroscopic water (roughly 0.03 for mineral soils)
        hygroscopic_water = 0.03
        plant_available_water = whc_total - hygroscopic_water

        # In volumetric terms (cm³/cm³ × 100 = percent)
        plant_available_percent = plant_available_water * 100

        # Depth of water available per depth of soil
        # Typical topsoil 30cm
        water_available_per_30cm = plant_available_water * 300  # mm

        return {
            "texture_class": texture,
            "sand_percent": sand_percent,
            "silt_percent": silt_percent,
            "clay_percent": clay_percent,
            "organic_matter_percent": om_percent,
            "field_capacity_percent": round(whc_total * 100, 1),
            "wilting_point_percent": round(hygroscopic_water * 100, 1),
            "plant_available_water_percent": round(plant_available_percent, 1),
            "available_water_per_30cm_mm": round(water_available_per_30cm, 1),
            "saturation_percent": round((whc_total + 0.15) * 100, 1),
            "water_holding_quality": "Excellent" if plant_available_percent >= 20 else "Good" if plant_available_percent >= 15 else "Fair" if plant_available_percent >= 10 else "Poor"
        }


def demonstrate_soil_composition():
    """Demonstrate soil texture analysis - Q16:10-11"""
    dynamics = SoilDynamics()

    print("=" * 60)
    print("Q16:10-11 SOIL COMPOSITION ANALYSIS")
    print("=" * 60)

    result = dynamics.soil_composition(sand_percent=40, silt_percent=40, clay_percent=20)

    print(f"Texture Class: {result['texture_class'].upper()}")
    print(f"Composition: {result['sand_percent']:.0f}% Sand, {result['silt_percent']:.0f}% Silt, {result['clay_percent']:.0f}% Clay")
    print(f"Bulk Density: {result['bulk_density_g_cm3']} g/cm³")
    print(f"Total Porosity: {result['total_porosity_percent']:.1f}%")
    print(f"Properties: {result['texture_properties']}")
    print()


def demonstrate_nutrient_cycling():
    """Demonstrate nutrient cycling - Q16:10-11"""
    dynamics = SoilDynamics()

    print("=" * 60)
    print("NUTRIENT CYCLING ANALYSIS")
    print("=" * 60)

    result = dynamics.nutrient_cycling(nitrogen_mg_kg=50, phosphorus_mg_kg=15,
                                      potassium_mg_kg=120, organic_matter_percent=3.0)

    print(f"Nitrogen: {result['nitrogen_mg_kg']} mg/kg ({result['nitrogen_status']})")
    print(f"Phosphorus: {result['phosphorus_mg_kg']} mg/kg ({result['phosphorus_status']})")
    print(f"Potassium: {result['potassium_mg_kg']} mg/kg ({result['potassium_status']})")
    print(f"Organic Matter: {result['organic_matter_percent']}%")
    print(f"Fertility Status: {result['overall_fertility']}")
    print()


if __name__ == "__main__":
    demonstrate_soil_composition()
    demonstrate_nutrient_cycling()
