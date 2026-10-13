"""
Agriculture Climate Effects Module - Quranic Principles
======================================================
Implements climate impact assessment from Quranic environmental references.

Quranic References:
- Q27:88: "You see the mountains and think them firmly fixed: but they pass by
  like the passing of clouds. Such is the artistry of Allah"
- Q23:18: "And We send down water from the sky in due measure, and We cause it
  to soak in the soil; and We certainly are able to drain it off"
- Q27:20: Wind bringing glad tidings
- Q13:12-13: Signs in the heavens and earth, variations in night and day

This module covers temperature, rainfall, wind, and frost effects on crop
production and climate resilience strategies.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
import math


@dataclass
class CropTemperatureOptimum:
    """Crop temperature specification"""
    crop: str
    base_temp: float
    optimal_temp: float
    max_temp: float
    chilling_requirement: float  # Hours below threshold


class ClimateEffects:
    """
    Climate impacts on agriculture based on Quranic principles.

    References:
    - Q27:88: Variable weather and wind patterns
    - Q23:18: Rain and water cycle
    - Q13:12-13: Natural variations affecting crops
    """

    # Crop temperature optima
    CROP_TEMPERATURE = {
        "wheat": CropTemperatureOptimum(
            crop="wheat",
            base_temp=0.0,
            optimal_temp=20.0,
            max_temp=32.0,
            chilling_requirement=100  # Vernalization hours
        ),
        "rice": CropTemperatureOptimum(
            crop="rice",
            base_temp=8.0,
            optimal_temp=28.0,
            max_temp=38.0,
            chilling_requirement=0
        ),
        "corn": CropTemperatureOptimum(
            crop="corn",
            base_temp=8.0,
            optimal_temp=25.0,
            max_temp=35.0,
            chilling_requirement=0
        ),
        "date_palm": CropTemperatureOptimum(
            crop="date_palm",
            base_temp=15.0,
            optimal_temp=30.0,
            max_temp=50.0,
            chilling_requirement=0
        ),
        "vegetables": CropTemperatureOptimum(
            crop="vegetables",
            base_temp=5.0,
            optimal_temp=18.0,
            max_temp=28.0,
            chilling_requirement=50
        )
    }

    def __init__(self):
        """Initialize climate effects framework"""
        self.climate_data = {}

    def temperature_impact_on_growth(self, crop_name: str, daily_temperature: float) -> Dict:
        """
        Assess temperature impact on crop growth and development.

        Args:
            crop_name: Crop name
            daily_temperature: Daily temperature (°C)

        Returns:
            Temperature impact analysis

        Reference: Q23:18 - Water and climate variation effects
        """
        if crop_name not in self.CROP_TEMPERATURE:
            raise ValueError(f"Crop '{crop_name}' not found")

        crop = self.CROP_TEMPERATURE[crop_name]

        # Temperature stress factor
        if daily_temperature < crop.base_temp:
            stress_factor = 0.0
            condition = "Below base temperature - no development"
        elif daily_temperature < crop.optimal_temp:
            # Linear increase toward optimal
            stress_factor = (daily_temperature - crop.base_temp) / (crop.optimal_temp - crop.base_temp)
            condition = "Suboptimal but acceptable"
        elif daily_temperature <= crop.max_temp:
            # Decrease from optimal to maximum
            stress_factor = 1.0 - ((daily_temperature - crop.optimal_temp) / (crop.max_temp - crop.optimal_temp)) ** 2
            condition = "Near optimal or approaching maximum"
        else:
            stress_factor = 0.0
            condition = "Exceeds maximum - heat stress"

        # Specific impacts
        if daily_temperature < crop.base_temp:
            impacts = ["Dormancy/no growth", "Frost risk"]
        elif daily_temperature < crop.optimal_temp - 5:
            impacts = ["Slow growth", "Delayed development"]
        elif daily_temperature > crop.max_temp:
            impacts = ["Heat sterility", "Reduced photosynthesis", "Increased evapotranspiration"]
        else:
            impacts = ["Normal development"]

        # Yield impact (approximate)
        yield_impact_percent = stress_factor * 100 - 20  # 80-100% is normal, below is reduced

        return {
            "crop": crop_name,
            "daily_temperature_c": daily_temperature,
            "base_temperature_c": crop.base_temp,
            "optimal_temperature_c": crop.optimal_temp,
            "maximum_temperature_c": crop.max_temp,
            "temperature_stress_factor": round(stress_factor, 2),
            "temperature_condition": condition,
            "specific_impacts": impacts,
            "relative_yield_impact_percent": round(yield_impact_percent, 1),
            "growing_degree_days_accumulated": max(0, daily_temperature - crop.base_temp)
        }

    def rainfall_amount_effect(self, crop_name: str, rainfall_mm: float,
                              water_requirement_mm: float) -> Dict:
        """
        Assess rainfall adequacy and drought/flood effects.

        Args:
            crop_name: Crop name
            rainfall_mm: Rainfall received (mm)
            water_requirement_mm: Total water requirement (mm)

        Returns:
            Rainfall impact analysis

        Reference: Q23:18 - "Water in due measure"
        """
        if crop_name not in self.CROP_TEMPERATURE:
            raise ValueError(f"Crop '{crop_name}' not found")

        # Water balance
        water_balance = rainfall_mm - water_requirement_mm
        balance_percent = (rainfall_mm / water_requirement_mm * 100) if water_requirement_mm > 0 else 0

        # Condition assessment
        if balance_percent < 30:
            condition = "Severe drought"
            yield_reduction = 70
        elif balance_percent < 50:
            condition = "Moderate drought"
            yield_reduction = 40
        elif balance_percent < 70:
            condition = "Mild drought"
            yield_reduction = 15
        elif balance_percent < 85:
            condition = "Adequate but slightly dry"
            yield_reduction = 5
        elif balance_percent < 115:
            condition = "Optimal moisture"
            yield_reduction = 0
        elif balance_percent < 135:
            condition = "Slightly wet"
            yield_reduction = 5
        else:
            condition = "Waterlogged - flooding risk"
            yield_reduction = 50

        # Drought/flood impacts
        if rainfall_mm < water_requirement_mm * 0.5:
            specific_impacts = ["Wilting", "Reduced biomass", "Early senescence"]
        elif rainfall_mm < water_requirement_mm * 0.85:
            specific_impacts = ["Stunted growth", "Reduced yield"]
        elif rainfall_mm > water_requirement_mm * 1.5:
            specific_impacts = ["Root rot risk", "Nutrient leaching", "Fungal diseases"]
        else:
            specific_impacts = ["Normal development"]

        return {
            "crop": crop_name,
            "rainfall_received_mm": rainfall_mm,
            "water_requirement_mm": water_requirement_mm,
            "water_balance_mm": water_balance,
            "balance_percent": round(balance_percent, 1),
            "moisture_condition": condition,
            "specific_impacts": specific_impacts,
            "estimated_yield_reduction_percent": yield_reduction,
            "drought_or_flood_status": "Drought" if balance_percent < 85 else "Optimal" if balance_percent < 115 else "Excess water"
        }

    def wind_damage_assessment(self, crop_name: str, wind_speed_m_s: float,
                              crop_height_m: float = 1.0) -> Dict:
        """
        Assess wind damage risk (lodging, desiccation).

        Args:
            crop_name: Crop name
            wind_speed_m_s: Wind speed in m/s
            crop_height_m: Crop height in meters

        Returns:
            Wind damage assessment

        Reference: Q27:88 - Wind as a force affecting crops
        """
        if crop_name not in self.CROP_TEMPERATURE:
            raise ValueError(f"Crop '{crop_name}' not found")

        # Critical wind speed for crop (varies by crop and growth stage)
        critical_wind_speed = {
            "wheat": 10.0,
            "rice": 8.0,
            "corn": 12.0,
            "date_palm": 15.0,
            "vegetables": 6.0
        }.get(crop_name, 10.0)

        # Damage probability
        if wind_speed_m_s < critical_wind_speed * 0.5:
            lodging_risk = 0
            damage_type = "No risk"
        elif wind_speed_m_s < critical_wind_speed * 0.75:
            lodging_risk = 15
            damage_type = "Minor desiccation"
        elif wind_speed_m_s < critical_wind_speed:
            lodging_risk = 40
            damage_type = "Moderate lodging risk"
        elif wind_speed_m_s < critical_wind_speed * 1.5:
            lodging_risk = 75
            damage_type = "Severe lodging likely"
        else:
            lodging_risk = 90
            damage_type = "Extreme damage - crop failure"

        # Evaporative demand from wind
        # Reference ET = wind_speed × (e_s - e_a) / wind_function
        desiccation_effect = wind_speed_m_s * 0.15  # mm/day increase in ET

        # Structural failure risk
        # Wind pressure = 0.5 × ρ × v²
        # Assume crop density ~100 kg/m³ equivalent
        wind_pressure_pa = 0.5 * 100 * (wind_speed_m_s ** 2)

        # Required stem strength (Pascal, approximate)
        required_stem_strength = wind_pressure_pa * crop_height_m / 10

        return {
            "crop": crop_name,
            "wind_speed_m_s": wind_speed_m_s,
            "critical_wind_speed_m_s": critical_wind_speed,
            "crop_height_m": crop_height_m,
            "wind_pressure_pa": round(wind_pressure_pa, 0),
            "lodging_risk_percent": lodging_risk,
            "damage_type": damage_type,
            "desiccation_effect_mm_day": round(desiccation_effect, 2),
            "structural_failure_risk": "High" if lodging_risk > 70 else "Moderate" if lodging_risk > 30 else "Low",
            "protection_recommendation": "Windbreak/shelter belts recommended" if wind_speed_m_s > critical_wind_speed * 0.75 else "Monitor conditions"
        }

    def frost_risk_analysis(self, latitude: float, elevation_m: float,
                           minimum_temperature_c: float,
                           spring_frost_probability: float = 0.3) -> Dict:
        """
        Assess frost risk for crop production.

        Args:
            latitude: Geographic latitude (degrees)
            elevation_m: Elevation above sea level (meters)
            minimum_temperature_c: Minimum expected temperature (°C)
            spring_frost_probability: Probability of spring frost (0-1)

        Returns:
            Frost risk analysis and mitigation

        Reference: Q23:18 - Climate variations and timing
        """
        # Frost line elevation effect
        # Temperature decreases ~0.65°C per 100m elevation
        elevation_temperature_reduction = (elevation_m / 100) * 0.65

        # Latitude effect (simplified, more frost risk at higher latitude)
        latitude_frost_risk = abs(latitude) / 90  # 0 at equator, 1 at poles

        # Adjusted minimum temperature
        adjusted_minimum_temp = minimum_temperature_c - elevation_temperature_reduction

        # Frost occurrence
        freeze_threshold = 0  # °C
        frost_risk = 0 if adjusted_minimum_temp > 0 else 100 * (1 - adjusted_minimum_temp / -10)
        frost_risk = max(0, min(100, frost_risk))

        # Spring frost risk (during sensitive growth stages)
        spring_frost_risk_adjusted = spring_frost_probability * 100 * latitude_frost_risk

        # Crop sensitivity
        frost_sensitive_crops = {
            "rice": 0.1,  # Very sensitive
            "corn": 0.2,
            "date_palm": 0.4,
            "vegetables": 0.3,
            "wheat": 0.05  # Most cold-tolerant
        }

        crop_sensitivity = frost_sensitive_crops.get("wheat", 0.2)
        effective_frost_risk = frost_risk * crop_sensitivity / 100

        # Mitigation strategies
        strategies = []
        if effective_frost_risk > 50:
            strategies = ["Frost protection (irrigation, heating, covers)", "Frost-tolerant varieties"]
        elif effective_frost_risk > 20:
            strategies = ["Frost-resistant varieties", "Timing plantings after frost"]
        else:
            strategies = ["Monitor forecast", "Standard management"]

        return {
            "location_latitude": latitude,
            "elevation_m": elevation_m,
            "minimum_temperature_c": minimum_temperature_c,
            "elevation_temperature_effect_c": round(-elevation_temperature_reduction, 2),
            "adjusted_minimum_temperature_c": round(adjusted_minimum_temp, 1),
            "frost_occurrence_probability_percent": round(frost_risk, 1),
            "spring_frost_risk_percent": round(spring_frost_risk_adjusted, 1),
            "effective_crop_frost_risk_percent": round(effective_frost_risk, 1),
            "frost_severity": "Severe" if effective_frost_risk > 70 else "Moderate" if effective_frost_risk > 30 else "Low",
            "mitigation_strategies": strategies,
            "planting_window_recommendation": "Delay planting until after frost danger" if effective_frost_risk > 50 else "Standard timing acceptable"
        }

    def climate_resilience_strategies(self, crop_name: str, climate_scenarios: List[Dict]) -> Dict:
        """
        Develop climate adaptation strategies.

        Args:
            crop_name: Crop name
            climate_scenarios: List of climate change scenarios with temperature/rainfall changes

        Returns:
            Resilience and adaptation recommendations

        Reference: Q13:12-13 - Adaptability and variability
        """
        if crop_name not in self.CROP_TEMPERATURE:
            raise ValueError(f"Crop '{crop_name}' not found")

        strategies = {
            "plant_breeding": [
                "Develop heat-tolerant varieties",
                "Improve drought resistance",
                "Select cold-tolerant germplasm"
            ],
            "crop_management": [
                "Adjust planting dates for new climate",
                "Implement water conservation practices",
                "Use drought-resistant rootstocks",
                "Mulching and shade management"
            ],
            "irrigation_technology": [
                "Shift to drip irrigation (water saving)",
                "Improve irrigation efficiency",
                "Develop rainwater harvesting systems",
                "Subsurface drip for water conservation"
            ],
            "agronomic_practices": [
                "Crop diversification",
                "Agroforestry systems",
                "Conservation agriculture",
                "Soil carbon sequestration"
            ],
            "infrastructure": [
                "Water storage and reservoirs",
                "Weather forecasting systems",
                "Frost protection equipment",
                "Windbreaks and shelter belts"
            ]
        }

        # Analyze scenarios
        average_temp_change = sum(s.get("temperature_change_c", 0) for s in climate_scenarios) / len(climate_scenarios) if climate_scenarios else 0
        average_rainfall_change = sum(s.get("rainfall_change_percent", 0) for s in climate_scenarios) / len(climate_scenarios) if climate_scenarios else 0

        # Resilience assessment
        if average_temp_change > 2 or abs(average_rainfall_change) > 30:
            resilience_level = "Major adaptation required"
        elif average_temp_change > 1 or abs(average_rainfall_change) > 15:
            resilience_level = "Moderate adaptation needed"
        else:
            resilience_level = "Existing systems likely adequate"

        return {
            "crop": crop_name,
            "number_scenarios": len(climate_scenarios),
            "average_temperature_change_c": round(average_temp_change, 1),
            "average_rainfall_change_percent": round(average_rainfall_change, 1),
            "resilience_level": resilience_level,
            "adaptation_strategies": strategies,
            "priority_actions": [
                strategies["crop_management"][0],
                strategies["irrigation_technology"][0],
                strategies["plant_breeding"][0]
            ],
            "timeframe_implementation": "Immediate (5 years)" if resilience_level == "Major adaptation required" else "Medium-term (10 years)"
        }


def demonstrate_temperature_impact():
    """Demonstrate temperature effects on crops"""
    climate = ClimateEffects()

    print("=" * 60)
    print("TEMPERATURE IMPACT ON CROP GROWTH")
    print("=" * 60)

    result = climate.temperature_impact_on_growth("wheat", daily_temperature=22.0)

    print(f"Crop: {result['crop'].upper()}")
    print(f"Temperature: {result['daily_temperature_c']}°C")
    print(f"Optimal: {result['optimal_temperature_c']}°C")
    print(f"Stress Factor: {result['temperature_stress_factor']:.2f}")
    print(f"Condition: {result['temperature_condition']}")
    print()


def demonstrate_frost_risk():
    """Demonstrate frost risk assessment"""
    climate = ClimateEffects()

    print("=" * 60)
    print("FROST RISK ASSESSMENT")
    print("=" * 60)

    result = climate.frost_risk_analysis(latitude=45.0, elevation_m=500,
                                        minimum_temperature_c=-3.0)

    print(f"Latitude: {result['location_latitude']}°")
    print(f"Elevation: {result['elevation_m']}m")
    print(f"Minimum Temperature: {result['minimum_temperature_c']}°C")
    print(f"Frost Risk: {result['effective_crop_frost_risk_percent']:.1f}%")
    print(f"Severity: {result['frost_severity']}")
    print()


if __name__ == "__main__":
    demonstrate_temperature_impact()
    demonstrate_frost_risk()
