"""
Agriculture Crop Growth Module - Quranic Principles
==================================================
Implements crop growth dynamics from Quranic agricultural references.

Quranic References:
- Q48:29: "Like vegetation that produces its shoots, strengthens them, becomes
  thick and stands firm on its stalks"
- Q6:99: "And it is He who sends down water from the sky... from which We produce
  vegetation of every kind: green crops, date clusters hanging low and near"
- Q80:31: "The sustenance which We send down for you... from it grows your gardens"
- Q16:10-11: Progression from seed to mature vegetation

This module covers growth stages, biomass accumulation, yield prediction,
and phenological development based on temperature.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
import math


@dataclass
class GrowthStage:
    """Growth stage specification"""
    name: str
    days_into_season: Tuple[int, int]  # (min, max)
    gdd_requirement: Tuple[int, int]  # Growing Degree Days
    biomass_fraction: float  # % of total at maturity
    leaf_area_index: float  # LAI
    water_requirement_percent: float


class CropGrowth:
    """
    Crop growth based on Quranic agricultural principles.

    References:
    - Q48:29: Complete vegetation growth stages
    - Q6:99: Date palms and garden vegetables
    - Q80:31: Growth from water and sunlight
    """

    # Crop specifications (Quranic crops)
    CROPS = {
        "wheat": {
            "days_to_maturity": 120,
            "base_temperature": 0.0,  # °C
            "optimal_temperature": 20.0,
            "max_temperature": 35.0,
            "gdd_requirement": 1500,  # Growing degree days
            "max_grain_yield": 8000,  # kg/ha
            "reference_evapotranspiration": 400,  # mm
            "water_requirement": 400,  # mm/season
            "quranic_reference": "Q16:10, Q17:91"
        },
        "date_palm": {
            "days_to_maturity": 210,
            "base_temperature": 10.0,
            "optimal_temperature": 28.0,
            "max_temperature": 50.0,
            "gdd_requirement": 3000,
            "max_grain_yield": 100000,  # kg/ha for mature tree
            "reference_evapotranspiration": 600,
            "water_requirement": 1200,  # mm/year
            "quranic_reference": "Q6:99, Q13:4"
        },
        "rice": {
            "days_to_maturity": 150,
            "base_temperature": 8.0,
            "optimal_temperature": 28.0,
            "max_temperature": 40.0,
            "gdd_requirement": 1800,
            "max_grain_yield": 10000,  # kg/ha
            "reference_evapotranspiration": 500,
            "water_requirement": 1200,  # mm/season (with flooding)
            "quranic_reference": "Q80:31"
        },
        "corn": {
            "days_to_maturity": 120,
            "base_temperature": 8.0,
            "optimal_temperature": 25.0,
            "max_temperature": 40.0,
            "gdd_requirement": 1400,
            "max_grain_yield": 12000,  # kg/ha
            "reference_evapotranspiration": 450,
            "water_requirement": 500,  # mm/season
            "quranic_reference": "Q80:31"
        },
        "vegetables": {
            "days_to_maturity": 60,
            "base_temperature": 5.0,
            "optimal_temperature": 18.0,
            "max_temperature": 30.0,
            "gdd_requirement": 800,
            "max_grain_yield": 50000,  # kg/ha (high productivity)
            "reference_evapotranspiration": 300,
            "water_requirement": 300,  # mm/season
            "quranic_reference": "Q6:99"
        }
    }

    # Growth stages (Q48:29 - "strengthens, becomes thick, stands firm")
    GROWTH_STAGES_TEMPLATE = [
        GrowthStage(
            name="Germination",
            days_into_season=(0, 10),
            gdd_requirement=(0, 100),
            biomass_fraction=0.01,
            leaf_area_index=0.1,
            water_requirement_percent=15
        ),
        GrowthStage(
            name="Seedling",
            days_into_season=(10, 25),
            gdd_requirement=(100, 250),
            biomass_fraction=0.05,
            leaf_area_index=0.5,
            water_requirement_percent=20
        ),
        GrowthStage(
            name="Vegetative",
            days_into_season=(25, 60),
            gdd_requirement=(250, 700),
            biomass_fraction=0.30,
            leaf_area_index=3.0,
            water_requirement_percent=40
        ),
        GrowthStage(
            name="Reproductive",
            days_into_season=(60, 100),
            gdd_requirement=(700, 1300),
            biomass_fraction=0.70,
            leaf_area_index=4.5,
            water_requirement_percent=50
        ),
        GrowthStage(
            name="Maturity",
            days_into_season=(100, 150),
            gdd_requirement=(1300, 2000),
            biomass_fraction=1.00,
            leaf_area_index=1.0,
            water_requirement_percent=10
        )
    ]

    def __init__(self):
        """Initialize crop growth framework"""
        self.crop_data = {}

    def growth_stages(self, crop_name: str) -> Dict:
        """
        Define growth stages for specified crop.

        Reference: Q48:29 - "It produces its shoots, strengthens them,
        becomes thick, and stands firm on its stalks"

        Args:
            crop_name: Name of crop

        Returns:
            Growth stage timeline and characteristics

        Reference: Q48:29 - Complete vegetation growth progression
        """
        if crop_name not in self.CROPS:
            raise ValueError(f"Crop '{crop_name}' not found")

        crop = self.CROPS[crop_name]
        stages = []

        for stage in self.GROWTH_STAGES_TEMPLATE:
            # Adjust timeline for crop
            days_adjustment = crop["days_to_maturity"] / 150  # Normalize to wheat baseline
            gdd_adjustment = crop["gdd_requirement"] / 1500

            adjusted_stage = {
                "name": stage.name,
                "days_range": (
                    int(stage.days_into_season[0] * days_adjustment),
                    int(stage.days_into_season[1] * days_adjustment)
                ),
                "gdd_range": (
                    int(stage.gdd_requirement[0] * gdd_adjustment),
                    int(stage.gdd_requirement[1] * gdd_adjustment)
                ),
                "biomass_fraction": stage.biomass_fraction,
                "leaf_area_index": stage.leaf_area_index,
                "water_requirement_percent": stage.water_requirement_percent,
                "critical_period": stage.name in ["Vegetative", "Reproductive"]
            }
            stages.append(adjusted_stage)

        return {
            "crop": crop_name,
            "total_days": crop["days_to_maturity"],
            "total_gdd": crop["gdd_requirement"],
            "stages": stages,
            "quranic_reference": crop["quranic_reference"],
            "stage_sequence": "Germination → Seedling → Vegetative (strengthens) → Reproductive (becomes thick) → Maturity (stands firm)"
        }

    def biomass_accumulation(self, crop_name: str, current_stage: str,
                            daily_temperature: float = None,
                            water_availability: float = 1.0,
                            nutrient_availability: float = 1.0,
                            solar_radiation: float = 20.0) -> Dict:
        """
        Calculate biomass accumulation based on growth conditions.

        Biomass = f(temperature, water, nutrients, radiation)

        Args:
            crop_name: Crop name
            current_stage: Current growth stage name
            daily_temperature: Daily average temperature (°C)
            water_availability: Water availability factor (0-1)
            nutrient_availability: Nutrient availability factor (0-1)
            solar_radiation: Solar radiation (MJ/m²/day)

        Returns:
            Biomass accumulation analysis

        Reference: Q48:29 - Growth progression with accumulation
        """
        if crop_name not in self.CROPS:
            raise ValueError(f"Crop '{crop_name}' not found")

        crop = self.CROPS[crop_name]

        # Default temperature if not provided
        if daily_temperature is None:
            daily_temperature = crop["optimal_temperature"]

        # Temperature stress factor
        base_temp = crop["base_temperature"]
        opt_temp = crop["optimal_temperature"]
        max_temp = crop["max_temperature"]

        if daily_temperature < base_temp:
            temp_factor = 0.0
        elif daily_temperature < opt_temp:
            temp_factor = (daily_temperature - base_temp) / (opt_temp - base_temp)
        elif daily_temperature < max_temp:
            temp_factor = 1.0 - ((daily_temperature - opt_temp) / (max_temp - opt_temp)) ** 2
        else:
            temp_factor = 0.0

        # Radiation use efficiency (RUE)
        rue = 2.0  # g/MJ (typical for C3 crops)
        if "corn" in crop_name.lower():
            rue = 2.5  # C4 crops are more efficient

        # Photosynthetic rate (simplified)
        daily_biomass = (rue * solar_radiation *
                        temp_factor * water_availability * nutrient_availability)

        # Water stress effect
        if water_availability < 0.7:
            stress_type = "Severe drought stress"
        elif water_availability < 0.85:
            stress_type = "Moderate water stress"
        else:
            stress_type = "Adequate water"

        # Combined stress factor
        total_stress_factor = temp_factor * water_availability * nutrient_availability

        return {
            "crop": crop_name,
            "stage": current_stage,
            "daily_temperature_c": daily_temperature,
            "temperature_factor": round(temp_factor, 3),
            "water_availability_factor": water_availability,
            "nutrient_availability_factor": nutrient_availability,
            "solar_radiation_mj_m2_day": solar_radiation,
            "radiation_use_efficiency_g_mj": rue,
            "daily_biomass_accumulation_g_m2": round(daily_biomass, 2),
            "water_stress_status": stress_type,
            "overall_stress_factor": round(total_stress_factor, 3),
            "growth_condition": "Optimal" if total_stress_factor > 0.8 else "Good" if total_stress_factor > 0.6 else "Suboptimal"
        }

    def yield_prediction(self, crop_name: str, biomass_produced: float,
                        harvest_index: float = None,
                        water_stress_factor: float = 1.0,
                        pest_damage_factor: float = 1.0) -> Dict:
        """
        Predict crop yield based on biomass and environmental factors.

        Yield = Biomass × Harvest Index × Stress Factors

        Args:
            crop_name: Crop name
            biomass_produced: Total above-ground biomass (kg/ha)
            harvest_index: Fraction of biomass as harvestable grain (if None, use crop default)
            water_stress_factor: Yield reduction from water stress (0-1)
            pest_damage_factor: Yield reduction from pest damage (0-1)

        Returns:
            Yield prediction and quality assessment

        Reference: Q48:29 - Productive mature crop
        """
        if crop_name not in self.CROPS:
            raise ValueError(f"Crop '{crop_name}' not found")

        crop = self.CROPS[crop_name]
        max_yield = crop["max_grain_yield"]

        # Default harvest index (varies by crop)
        if harvest_index is None:
            harvest_index = {
                "wheat": 0.45,
                "rice": 0.50,
                "corn": 0.50,
                "date_palm": 0.20,  # Lower for perennial
                "vegetables": 0.85   # High for vegetables
            }.get(crop_name, 0.40)

        # Calculate grain/economic yield
        economic_yield = biomass_produced * harvest_index
        grain_yield = economic_yield * water_stress_factor * pest_damage_factor

        # Yield as percent of potential
        yield_percent = (grain_yield / max_yield) * 100 if max_yield > 0 else 0

        # Quality assessment
        if yield_percent >= 90:
            quality = "Excellent - near potential"
        elif yield_percent >= 75:
            quality = "Good - acceptable"
        elif yield_percent >= 60:
            quality = "Moderate - below potential"
        elif yield_percent >= 40:
            quality = "Poor - significant losses"
        else:
            quality = "Very poor - crop failure risk"

        # Stress analysis
        stress_factor = water_stress_factor * pest_damage_factor
        if stress_factor < 0.7:
            stress_severity = "Severe"
        elif stress_factor < 0.85:
            stress_severity = "Moderate"
        else:
            stress_severity = "Minor"

        return {
            "crop": crop_name,
            "total_biomass_kg_ha": biomass_produced,
            "harvest_index": harvest_index,
            "economic_yield_kg_ha": round(economic_yield, 0),
            "grain_yield_kg_ha": round(grain_yield, 0),
            "grain_yield_tons_ha": round(grain_yield / 1000, 2),
            "maximum_potential_yield_kg_ha": max_yield,
            "yield_as_percent_potential": round(yield_percent, 1),
            "quality_assessment": quality,
            "water_stress_factor": water_stress_factor,
            "pest_damage_factor": pest_damage_factor,
            "combined_stress_factor": round(stress_factor, 3),
            "stress_severity": stress_severity,
            "yield_loss_from_stress_percent": round((1 - stress_factor) * 100, 1)
        }

    def phenological_development(self, crop_name: str, daily_temperatures: List[float],
                                base_temperature: float = None) -> Dict:
        """
        Calculate crop development using Growing Degree Days (GDD).

        GDD = Σ[(T_max + T_min)/2 - T_base] (when > T_base)

        Args:
            crop_name: Crop name
            daily_temperatures: List of daily average temperatures (°C)
            base_temperature: Base temperature for development (if None, use crop default)

        Returns:
            Phenological development timeline

        Reference: Q48:29 - Progressive growth stages
        """
        if crop_name not in self.CROPS:
            raise ValueError(f"Crop '{crop_name}' not found")

        crop = self.CROPS[crop_name]

        if base_temperature is None:
            base_temperature = crop["base_temperature"]

        # Calculate GDD accumulation
        gdd_total = 0
        gdd_by_day = []
        days_count = 0

        for temp in daily_temperatures:
            temp_above_base = max(0, temp - base_temperature)
            gdd_total += temp_above_base
            gdd_by_day.append(gdd_total)
            days_count += 1

        # Stage completion estimation
        gdd_target = crop["gdd_requirement"]
        percent_complete = (gdd_total / gdd_target) * 100 if gdd_target > 0 else 0

        # Estimate days to maturity
        if days_count > 0:
            avg_gdd_per_day = gdd_total / days_count
            if avg_gdd_per_day > 0:
                days_to_maturity_est = (gdd_target - gdd_total) / avg_gdd_per_day
            else:
                days_to_maturity_est = 0
        else:
            days_to_maturity_est = crop["days_to_maturity"]

        # Current stage estimation
        stage_names = ["Germination", "Seedling", "Vegetative", "Reproductive", "Maturity"]
        stage_gdd = [
            (0, 0.15 * gdd_target),
            (0.15 * gdd_target, 0.30 * gdd_target),
            (0.30 * gdd_target, 0.60 * gdd_target),
            (0.60 * gdd_target, 0.85 * gdd_target),
            (0.85 * gdd_target, gdd_target)
        ]

        current_stage = "Germination"
        for stage_name, (low, high) in zip(stage_names, stage_gdd):
            if low <= gdd_total <= high:
                current_stage = stage_name
                break
        if gdd_total > stage_gdd[-1][1]:
            current_stage = "Maturity"

        return {
            "crop": crop_name,
            "days_elapsed": days_count,
            "growing_degree_days_accumulated": round(gdd_total, 0),
            "gdd_requirement": gdd_target,
            "gdd_completed_percent": round(percent_complete, 1),
            "current_stage": current_stage,
            "estimated_days_to_maturity": round(days_to_maturity_est, 0),
            "average_gdd_per_day": round(avg_gdd_per_day, 1),
            "development_status": "On schedule" if 100 <= percent_complete <= 110 else "Ahead of schedule" if percent_complete > 110 else "Behind schedule"
        }

    def crop_calendar(self, crop_name: str, planting_date: str,
                     latitude: float = 30.0) -> Dict:
        """
        Generate crop calendar based on planting date and location.

        Args:
            crop_name: Crop name
            planting_date: Planting date as "MM-DD"
            latitude: Geographic latitude (for season estimation)

        Returns:
            Crop calendar with key dates

        Reference: Q80:31 - Seasonal crop production
        """
        if crop_name not in self.CROPS:
            raise ValueError(f"Crop '{crop_name}' not found")

        crop = self.CROPS[crop_name]

        # Parse date
        month, day = map(int, planting_date.split("-"))

        # Calculate key dates (simplified)
        days_to_maturity = crop["days_to_maturity"]

        # Stage timing
        germination_days = int(days_to_maturity * 0.07)
        vegetative_days = int(days_to_maturity * 0.25)
        reproductive_days = int(days_to_maturity * 0.35)
        maturity_days = int(days_to_maturity * 0.33)

        return {
            "crop": crop_name,
            "latitude": latitude,
            "planting_date": planting_date,
            "total_duration_days": days_to_maturity,
            "key_dates": {
                "planting": planting_date,
                "emergence_days": germination_days,
                "vegetative_end_days": germination_days + vegetative_days,
                "reproductive_start_days": germination_days + vegetative_days,
                "reproductive_end_days": germination_days + vegetative_days + reproductive_days,
                "maturity_days": days_to_maturity
            },
            "water_requirements": {
                "germination_percent": 15,
                "vegetative_percent": 25,
                "reproductive_percent": 40,
                "maturity_percent": 20,
                "total_mm": crop["water_requirement"]
            },
            "critical_periods": [
                f"Days {germination_days + vegetative_days}-{germination_days + vegetative_days + reproductive_days} (flowering/grain fill)"
            ]
        }


def demonstrate_growth_stages():
    """Demonstrate Q48:29 growth stages"""
    growth = CropGrowth()

    print("=" * 60)
    print("Q48:29 CROP GROWTH STAGES")
    print("=" * 60)

    result = growth.growth_stages("wheat")

    print(f"Crop: {result['crop'].upper()}")
    print(f"Total Duration: {result['total_days']} days")
    print(f"Total GDD: {result['total_gdd']}")
    print("\nGrowth Progression:")
    print(result['stage_sequence'])
    print()


def demonstrate_yield_prediction():
    """Demonstrate yield prediction"""
    growth = CropGrowth()

    print("=" * 60)
    print("YIELD PREDICTION ANALYSIS")
    print("=" * 60)

    result = growth.yield_prediction(
        crop_name="wheat",
        biomass_produced=12000,  # kg/ha
        water_stress_factor=0.9,
        pest_damage_factor=0.95
    )

    print(f"Crop: {result['crop'].upper()}")
    print(f"Total Biomass: {result['total_biomass_kg_ha']:.0f} kg/ha")
    print(f"Grain Yield: {result['grain_yield_tons_ha']:.2f} tons/ha")
    print(f"Percent of Potential: {result['yield_as_percent_potential']:.1f}%")
    print(f"Quality: {result['quality_assessment']}")
    print()


if __name__ == "__main__":
    demonstrate_growth_stages()
    demonstrate_yield_prediction()
