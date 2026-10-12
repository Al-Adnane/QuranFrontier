"""
Agriculture Irrigation Systems Module - Quranic Principles
==========================================================
Implements water management from Quranic irrigation examples.

Quranic References:
- Q2:164: "And the variation in the winds and clouds, subjugated between heaven and earth"
- Q80:31: "And the water from which We bring forth vegetation"
- Q21:30: "All living creatures we made from water"
- Q25:48-49: Rain and irrigation systems
- Q52:27: "Springs flowing beneath"

This module covers water requirements, irrigation scheduling, efficiency
assessment, rainwater harvesting, and drought management.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
import math


@dataclass
class ClimateData:
    """Climate data specification"""
    location: str
    latitude: float
    altitude: float
    temperature_avg: float
    temperature_max: float
    temperature_min: float
    humidity_percent: float
    wind_speed_m_s: float
    sunshine_hours: float
    rainfall_mm: float


class IrrigationSystems:
    """
    Irrigation systems based on Quranic water management principles.

    References:
    - Q2:164: Water cycle and rainfall
    - Q80:31: Water bringing forth sustenance
    - Q25:48-49: Water systems for agriculture
    - Q52:27: Springs (natural water sources)
    """

    # Crop water requirements (mm/season)
    CROP_ET_COEFFICIENT = {
        "wheat": {"initial": 0.3, "development": 0.7, "mid": 1.1, "late": 0.5},
        "rice": {"initial": 0.4, "development": 0.8, "mid": 1.2, "late": 0.6},
        "corn": {"initial": 0.3, "development": 0.8, "mid": 1.2, "late": 0.4},
        "date_palm": {"initial": 0.4, "development": 0.8, "mid": 1.0, "late": 0.8},
        "vegetables": {"initial": 0.4, "development": 0.6, "mid": 1.0, "late": 0.3}
    }

    # Reference evapotranspiration by climate type
    REFERENCE_ET = {
        "arid": {"low": 4.0, "high": 8.0},  # mm/day
        "semi_arid": {"low": 3.0, "high": 6.0},
        "temperate": {"low": 2.0, "high": 5.0},
        "tropical": {"low": 4.0, "high": 7.0}
    }

    # Irrigation method efficiencies (percent of water reaching root zone)
    EFFICIENCY = {
        "flood": 0.60,
        "sprinkler": 0.75,
        "drip": 0.90,
        "subsurface_drip": 0.95,
        "border": 0.65,
        "furrow": 0.70
    }

    def __init__(self):
        """Initialize irrigation systems framework"""
        self.irrigation_plans = {}

    def water_requirement_calculation(self, crop_name: str, reference_et: float,
                                     growth_stage: str = "mid") -> Dict:
        """
        Calculate crop water requirement using crop coefficients.

        ET_crop = ET_ref × K_c
        Where ET_ref = reference ET, K_c = crop coefficient

        Args:
            crop_name: Crop name
            reference_et: Reference evapotranspiration (mm/day)
            growth_stage: Growth stage (initial, development, mid, late)

        Returns:
            Water requirement analysis

        Reference: Q2:164 - Water sustaining all crops
        """
        if crop_name not in self.CROP_ET_COEFFICIENT:
            raise ValueError(f"Crop '{crop_name}' not found")

        if growth_stage not in self.CROP_ET_COEFFICIENT[crop_name]:
            growth_stage = "mid"

        crop_coeff = self.CROP_ET_COEFFICIENT[crop_name][growth_stage]

        # Crop ET
        crop_et = reference_et * crop_coeff

        # Daily requirement
        daily_requirement_mm = crop_et

        # Seasonal requirement (assuming 120-day season)
        season_length = {
            "wheat": 120,
            "rice": 150,
            "corn": 120,
            "date_palm": 365,  # Year-round
            "vegetables": 60
        }.get(crop_name, 120)

        seasonal_requirement = daily_requirement_mm * season_length

        # Soil water availability (typical)
        available_water_capacity = 0.15  # cm/cm depth
        root_depth = {
            "wheat": 100,  # cm
            "rice": 80,
            "corn": 120,
            "date_palm": 200,
            "vegetables": 60
        }.get(crop_name, 100)

        # Total available water in root zone
        available_water_total = available_water_capacity * root_depth / 10  # mm

        # Depletion fraction (when to irrigate, typically 50-75%)
        depletion_fraction = 0.50

        # Maximum interval between irrigations
        max_interval_days = (available_water_total * depletion_fraction / daily_requirement_mm) if daily_requirement_mm > 0 else 7

        return {
            "crop": crop_name,
            "growth_stage": growth_stage,
            "reference_et_mm_day": reference_et,
            "crop_coefficient_kc": crop_coeff,
            "crop_et_mm_day": round(crop_et, 2),
            "seasonal_water_requirement_mm": round(seasonal_requirement, 0),
            "seasonal_water_requirement_m3_ha": round(seasonal_requirement * 10, 0),
            "available_water_capacity_mm": round(available_water_total, 1),
            "maximum_interval_days": round(max_interval_days, 0)
        }

    def irrigation_schedule(self, crop_name: str, soil_texture: str,
                          reference_et: float, rainfall_mm: float = 0,
                          irrigation_days_available: int = 7) -> Dict:
        """
        Develop irrigation schedule based on water availability.

        Args:
            crop_name: Crop name
            soil_texture: Soil type (sandy, loam, clay)
            reference_et: Reference ET (mm/day)
            rainfall_mm: Rainfall during period (mm)
            irrigation_days_available: Days between irrigation opportunities

        Returns:
            Irrigation schedule recommendation

        Reference: Q25:48-49 - Scheduled water application
        """
        if crop_name not in self.CROP_ET_COEFFICIENT:
            raise ValueError(f"Crop '{crop_name}' not found")

        # Soil water holding capacity
        whc_mm = {
            "sandy": 100,
            "loam": 150,
            "clay": 200
        }.get(soil_texture, 150)

        # Daily water requirement (mid-season)
        crop_coeff = self.CROP_ET_COEFFICIENT[crop_name]["mid"]
        daily_requirement = reference_et * crop_coeff

        # Net irrigation requirement (before applying method efficiency)
        net_requirement = (daily_requirement * irrigation_days_available) - rainfall_mm
        net_requirement = max(0, net_requirement)  # Not negative

        # Leaching requirement (typically 10-15% more for salt management)
        leaching_fraction = 0.10
        gross_requirement = net_requirement / (1 - leaching_fraction) if leaching_fraction < 1 else net_requirement

        # Maximum application depth (avoid waterlogging)
        max_application_depth = whc_mm * 0.75  # Don't exceed 75% of AWC

        # Schedule recommendation
        if net_requirement > max_application_depth:
            schedule = f"Multiple irrigations ({int(net_requirement / max_application_depth) + 1}) every {irrigation_days_available} days"
        else:
            schedule = f"Single irrigation every {irrigation_days_available} days"

        # Water availability assessment
        if rainfall_mm >= daily_requirement * irrigation_days_available:
            water_status = "Rainfall sufficient - minimal irrigation needed"
        elif rainfall_mm >= daily_requirement * irrigation_days_available * 0.5:
            water_status = "Partial supplemental irrigation needed"
        else:
            water_status = "Full irrigation required"

        return {
            "crop": crop_name,
            "soil_texture": soil_texture,
            "irrigation_interval_days": irrigation_days_available,
            "reference_et_mm_day": reference_et,
            "crop_water_demand_mm": round(daily_requirement * irrigation_days_available, 1),
            "rainfall_mm": rainfall_mm,
            "net_irrigation_mm": round(max(0, net_requirement), 1),
            "gross_irrigation_requirement_mm": round(gross_requirement, 1),
            "leaching_requirement_mm": round(gross_requirement * leaching_fraction, 1),
            "schedule_recommendation": schedule,
            "water_availability_status": water_status,
            "soil_whc_mm": whc_mm,
            "max_safe_application_mm": round(max_application_depth, 1)
        }

    def water_efficiency(self, irrigation_method: str, application_efficiency: float = None,
                        soil_texture: str = "loam") -> Dict:
        """
        Assess irrigation water efficiency by method.

        Overall Efficiency = Application × Conveyance × Distribution

        Args:
            irrigation_method: Method name (flood, sprinkler, drip, etc.)
            application_efficiency: Custom application efficiency (0-1)
            soil_texture: Soil type affecting infiltration

        Returns:
            Water efficiency analysis

        Reference: Q25:67 - Balanced water use
        """
        if irrigation_method not in self.EFFICIENCY:
            raise ValueError(f"Method '{irrigation_method}' not found")

        # Base application efficiency
        base_efficiency = self.EFFICIENCY[irrigation_method]

        if application_efficiency is None:
            efficiency = base_efficiency
        else:
            efficiency = min(max(application_efficiency, 0), 1)

        # Soil infiltration adjustments
        infiltration_factor = {
            "sandy": 0.9,
            "loam": 0.95,
            "clay": 0.85
        }.get(soil_texture, 0.95)

        # Conveyance losses (5-10% for surface systems)
        conveyance_efficiency = 0.95 if irrigation_method == "drip" else 0.90

        # Overall system efficiency
        overall_efficiency = efficiency * infiltration_factor * conveyance_efficiency

        # Water requirement for 100 mm of plant-available water
        water_to_apply_mm = 100 / overall_efficiency if overall_efficiency > 0 else 100

        # Losses
        beneficial_use_mm = 100
        non_beneficial_loss_mm = water_to_apply_mm - beneficial_use_mm

        # Method comparison
        method_descriptions = {
            "flood": "Gravity-driven, simple, high labor",
            "sprinkler": "Overhead spray, moderate efficiency",
            "drip": "Localized delivery, highest efficiency",
            "subsurface_drip": "Underground, maximum efficiency",
            "border": "Furrow variation, good efficiency",
            "furrow": "Row-based, moderate efficiency"
        }

        # Optimization recommendations
        if overall_efficiency < 0.60:
            recommendation = "Urgent: System improvement needed"
        elif overall_efficiency < 0.75:
            recommendation = "Consider modern irrigation method"
        elif overall_efficiency < 0.85:
            recommendation = "Good: minor optimization possible"
        else:
            recommendation = "Excellent: highly efficient system"

        return {
            "irrigation_method": irrigation_method,
            "method_description": method_descriptions.get(irrigation_method, ""),
            "application_efficiency_percent": round(efficiency * 100, 1),
            "infiltration_factor": infiltration_factor,
            "soil_texture": soil_texture,
            "conveyance_efficiency_percent": round(conveyance_efficiency * 100, 1),
            "overall_system_efficiency_percent": round(overall_efficiency * 100, 1),
            "water_required_for_100mm_crop_mm": round(water_to_apply_mm, 1),
            "beneficial_use_mm": beneficial_use_mm,
            "non_beneficial_loss_mm": round(non_beneficial_loss_mm, 1),
            "loss_percentage": round((non_beneficial_loss_mm / water_to_apply_mm) * 100, 1),
            "recommendation": recommendation
        }

    def rainwater_harvesting(self, catchment_area_ha: float, annual_rainfall_mm: float,
                           runoff_coefficient: float = 0.5,
                           storage_efficiency: float = 0.85) -> Dict:
        """
        Calculate rainwater harvesting potential.

        Harvestable water = Rainfall × Area × Runoff_coefficient × Storage_efficiency

        Args:
            catchment_area_ha: Catchment area in hectares
            annual_rainfall_mm: Annual rainfall in mm
            runoff_coefficient: Fraction of rainfall becoming runoff (0.3-0.6)
            storage_efficiency: Storage system efficiency (0.7-0.9)

        Returns:
            Rainwater harvesting potential

        Reference: Q25:48-49 - Rainwater utilization
        """
        # Convert area to m²
        catchment_area_m2 = catchment_area_ha * 10000

        # Total water available
        total_rainfall = (annual_rainfall_mm / 1000) * catchment_area_m2  # m³

        # Runoff
        runoff_volume = total_rainfall * runoff_coefficient  # m³

        # Harvestable water (after storage losses)
        harvestable_water = runoff_volume * storage_efficiency  # m³

        # Per-hectare basis
        harvestable_per_ha = harvestable_water / catchment_area_ha  # m³/ha
        harvestable_per_ha_mm = (harvestable_water / catchment_area_m2) * 1000  # mm equivalent

        # Storage requirements for full season (120 days)
        daily_requirement = 5.0  # mm/day (typical mid-season)
        season_requirement = daily_requirement * 120  # mm = 600 mm

        # Can be met by rainwater harvesting?
        if harvestable_per_ha_mm >= season_requirement:
            sufficiency = "Rainwater adequate for full season"
        elif harvestable_per_ha_mm >= season_requirement * 0.5:
            sufficiency = "Rainwater covers 50-100% of needs"
        else:
            sufficiency = "Rainwater covers < 50% of needs (supplemental irrigation required)"

        # Tank sizing (for 60-day storage)
        storage_days = 60
        avg_daily_use = daily_requirement * (harvestable_per_ha / season_requirement) if season_requirement > 0 else 0
        tank_size_m3_per_ha = (avg_daily_use * storage_days / 1000) * 10000 / 1000

        return {
            "catchment_area_ha": catchment_area_ha,
            "annual_rainfall_mm": annual_rainfall_mm,
            "total_rainfall_volume_m3": round(total_rainfall, 0),
            "runoff_coefficient": runoff_coefficient,
            "runoff_volume_m3": round(runoff_volume, 0),
            "storage_efficiency": storage_efficiency,
            "harvestable_water_m3": round(harvestable_water, 0),
            "harvestable_per_ha_m3": round(harvestable_per_ha, 0),
            "harvestable_as_rainfall_mm": round(harvestable_per_ha_mm, 0),
            "irrigation_need_mm": 600,  # Typical season
            "sufficiency_status": sufficiency,
            "recommended_tank_size_m3_per_ha": round(tank_size_m3_per_ha, 1),
            "annual_water_security": "High" if harvestable_per_ha_mm >= 600 else "Moderate" if harvestable_per_ha_mm >= 300 else "Low"
        }

    def drought_management(self, crop_name: str, water_availability_mm: float,
                         water_requirement_mm: float) -> Dict:
        """
        Develop drought management strategies.

        Args:
            crop_name: Crop name
            water_availability_mm: Water available (mm)
            water_requirement_mm: Total water needed (mm)

        Returns:
            Drought mitigation strategies

        Reference: Q25:48-49 - Managing variable water availability
        """
        if crop_name not in self.CROP_ET_COEFFICIENT:
            raise ValueError(f"Crop '{crop_name}' not found")

        # Water stress assessment
        water_stress_ratio = water_availability_mm / water_requirement_mm if water_requirement_mm > 0 else 0

        # Yield reduction under drought (approximate)
        if water_stress_ratio >= 1.0:
            yield_reduction = 0
            severity = "No stress"
        elif water_stress_ratio >= 0.85:
            yield_reduction = (1 - water_stress_ratio) * 50  # 0-50% loss
            severity = "Mild"
        elif water_stress_ratio >= 0.70:
            yield_reduction = 15 + (1 - water_stress_ratio) * 100
            severity = "Moderate"
        elif water_stress_ratio >= 0.50:
            yield_reduction = 40 + (1 - water_stress_ratio) * 100
            severity = "Severe"
        else:
            yield_reduction = 70
            severity = "Extreme"

        # Management strategies
        strategies = []

        if water_stress_ratio < 0.5:
            strategies = [
                "Shift to drought-tolerant crops",
                "Reduce cultivated area",
                "Use deficit irrigation (critical periods only)",
                "Mulching to reduce evaporation",
                "Rainwater harvesting and storage"
            ]
        elif water_stress_ratio < 0.7:
            strategies = [
                "Deficit irrigation on non-critical periods",
                "Increase irrigation efficiency (drip system)",
                "Soil moisture management",
                "Crop variety selection (drought-tolerant)"
            ]
        elif water_stress_ratio < 0.85:
            strategies = [
                "Optimize irrigation schedule",
                "Improve water storage",
                "Mulching and soil conservation",
                "Monitor soil moisture"
            ]
        else:
            strategies = ["Continue normal management"]

        # Water-saving techniques efficiency
        techniques = {
            "mulching": 0.25,  # Reduces ET by 25%
            "conservation_tillage": 0.15,
            "drip_irrigation": 0.30,
            "rainwater_harvesting": 0.20,
            "crop_selection": 0.35,
            "deficit_irrigation": 0.40
        }

        return {
            "crop": crop_name,
            "water_available_mm": water_availability_mm,
            "water_required_mm": water_requirement_mm,
            "water_stress_ratio": round(water_stress_ratio, 2),
            "drought_severity": severity,
            "expected_yield_reduction_percent": round(yield_reduction, 1),
            "management_strategies": strategies,
            "water_saving_techniques": techniques,
            "potential_water_recovery_percent": round(sum(techniques.values()) * 20, 1),
            "recommendation": "Implement multiple strategies for resilience" if severity in ["Severe", "Extreme"] else "Optimize current management"
        }


def demonstrate_water_requirement():
    """Demonstrate Q2:164 water requirement calculation"""
    irrigation = IrrigationSystems()

    print("=" * 60)
    print("Q2:164 WATER REQUIREMENT CALCULATION")
    print("=" * 60)

    result = irrigation.water_requirement_calculation("wheat", reference_et=4.0, growth_stage="mid")

    print(f"Crop: {result['crop'].upper()}")
    print(f"Growth Stage: {result['growth_stage']}")
    print(f"Reference ET: {result['reference_et_mm_day']} mm/day")
    print(f"Crop ET: {result['crop_et_mm_day']} mm/day")
    print(f"Seasonal Requirement: {result['seasonal_water_requirement_mm']:.0f} mm")
    print(f"Maximum Irrigation Interval: {result['maximum_interval_days']:.0f} days")
    print()


def demonstrate_water_efficiency():
    """Demonstrate Q25:67 water efficiency comparison"""
    irrigation = IrrigationSystems()

    print("=" * 60)
    print("Q25:67 IRRIGATION EFFICIENCY COMPARISON")
    print("=" * 60)

    methods = ["flood", "sprinkler", "drip"]

    for method in methods:
        result = irrigation.water_efficiency(method)
        print(f"{method.upper()}:")
        print(f"  Efficiency: {result['overall_system_efficiency_percent']:.1f}%")
        print(f"  Water Loss: {result['loss_percentage']:.1f}%")
        print()


if __name__ == "__main__":
    demonstrate_water_requirement()
    demonstrate_water_efficiency()
