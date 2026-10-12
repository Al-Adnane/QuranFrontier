"""
Quranic Plant Physiology Module
Quranic References: Q80:31 (Vegetation from Earth), Q6:99 (Gardens)
"Then He caused it to grow as vegetation. Then We made it black seed.
That is Allah's determination and ordinance." - Q80:24-25

"...gardens wherein grapes, and grain for food, and date palms producing
bunches near ground level, and gardens of other plants..." - Q6:99

Scientific accuracy: Based on plant biology and agricultural science
"""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Tuple
import logging
import math


logger = logging.getLogger(__name__)


class PlantType(Enum):
    """Types of plants"""
    C3_PLANT = "c3_plant"  # Most plants, wheat, rice
    C4_PLANT = "c4_plant"  # Corn, sugarcane
    CAM_PLANT = "cam_plant"  # Cacti, succulents
    LEGUME = "legume"  # Nitrogen-fixing plants


class NutrientType(Enum):
    """Essential plant nutrients"""
    NITROGEN = "nitrogen"  # N - leaf growth
    PHOSPHORUS = "phosphorus"  # P - root development
    POTASSIUM = "potassium"  # K - water regulation
    CALCIUM = "calcium"  # Ca - cell structure
    MAGNESIUM = "magnesium"  # Mg - chlorophyll
    SULFUR = "sulfur"  # S - protein synthesis


@dataclass
class PhotosynthesisCondition:
    """Conditions affecting photosynthesis"""
    light_intensity_percent: float  # 0-100%
    co2_level_ppm: float  # CO2 concentration (typical = 400 ppm)
    temperature_celsius: float
    water_availability_percent: float


@dataclass
class SoilNutrient:
    """Represents soil nutrient concentration"""
    nutrient_type: NutrientType
    concentration_ppm: float
    availability_percent: float  # How much plant can actually absorb
    uptake_rate_mg_per_day: float


@dataclass
class RootSystem:
    """Models root system characteristics"""
    root_type: str  # Fibrous, taproot, etc.
    total_length_meters: float
    surface_area_square_meters: float
    root_hair_density_per_cm: int
    water_absorption_rate_liters_per_day: float


@dataclass
class SeedState:
    """Models seed germination state"""
    species: str
    water_content_percent: float
    germination_stage: str  # Dormant, imbibing, germinating, seedling
    root_emergence_days: Optional[int]
    shoot_emergence_days: Optional[int]


class PhotosynthesisModel:
    """Models photosynthetic rate and light/dark reactions"""

    @staticmethod
    def light_reactions(light_intensity_percent: float) -> Dict:
        """
        Model light-dependent reactions in thylakoid membrane.

        2 H2O + Light → O2 + 4 H+ + 4 e- → NADPH + ATP

        Args:
            light_intensity_percent: Percentage of full sunlight (0-100)

        Returns:
            Dict with light reaction products
        """
        # Light saturates at ~70% of full sunlight
        saturated_intensity = min(1.0, light_intensity_percent / 70)

        # Products scale with light intensity
        o2_production = 100 * saturated_intensity  # Arbitrary units
        atp_production = 150 * saturated_intensity
        nadph_production = 100 * saturated_intensity

        return {
            "light_intensity_percent": light_intensity_percent,
            "saturated": saturated_intensity >= 0.99,
            "oxygen_production_units": o2_production,
            "atp_production": atp_production,
            "nadph_production": nadph_production,
            "photosystem_ii_active": light_intensity_percent > 1,
            "photosystem_i_active": light_intensity_percent > 1,
            "water_splitting": "2 H2O → O2 + 4 H+ + 4 e-",
            "electron_transport": "Through cytochrome b6f to PSI",
            "atp_synthesis": "Chemiosmotic coupling across thylakoid membrane"
        }

    @staticmethod
    def dark_reactions(atp_available: float, nadph_available: float, co2_ppm: float) -> Dict:
        """
        Model Calvin cycle (dark reactions/carbon fixation).

        3 CO2 + 9 ATP + 6 NADPH → Glucose + 9 ADP + 6 NADP+

        Args:
            atp_available: ATP molecules available from light reactions
            nadph_available: NADPH molecules available from light reactions
            co2_ppm: CO2 concentration in ppm

        Returns:
            Dict with Calvin cycle products
        """
        # CO2 fixation depends on concentration (typical = 400 ppm)
        co2_availability = min(1.0, co2_ppm / 400)

        # Glucose production limited by ATP and NADPH availability
        atp_limit = atp_available / 9  # Need 9 ATP per glucose
        nadph_limit = nadph_available / 6  # Need 6 NADPH per glucose
        glucose_production = min(atp_limit, nadph_limit) * co2_availability

        return {
            "co2_concentration_ppm": co2_ppm,
            "co2_fixation_rate": "RuBisCO catalyzes CO2 fixation",
            "atp_required": 9,
            "nadph_required": 6,
            "glucose_produced": glucose_production,
            "cycle_steps": [
                "Carbon fixation: CO2 + RuBP → 3-PG (RuBisCO enzyme)",
                "Reduction: 3-PG → G3P (uses ATP and NADPH)",
                "Regeneration: G3P → RuBP (uses ATP)"
            ],
            "limiting_factor": "Light intensity or CO2 concentration",
            "note": "Dark reactions occur in stroma (not at night, unless Calvin cycle)"
        }

    @staticmethod
    def photosynthesis_rate(
        light_intensity_percent: float,
        co2_level_ppm: float,
        temperature_celsius: float,
        water_availability_percent: float
    ) -> float:
        """
        Calculate net photosynthesis rate based on environmental factors.

        Photosynthesis = f(Light, CO2, Temperature, Water)

        Args:
            light_intensity_percent: Light availability (0-100%)
            co2_level_ppm: CO2 concentration
            temperature_celsius: Temperature in Celsius
            water_availability_percent: Water availability (0-100%)

        Returns:
            Net photosynthesis rate (relative units)
        """
        # Light factor: sigmoidal response, saturates at ~70%
        light_factor = light_intensity_percent / (70 + light_intensity_percent)

        # CO2 factor: increases with concentration up to ~1000 ppm
        co2_factor = co2_level_ppm / (400 + co2_level_ppm)

        # Temperature factor: optimum around 25°C for most C3 plants
        temp_optimum = 25
        if 0 <= temperature_celsius <= 40:
            temp_factor = math.sin((temperature_celsius / 40) * math.pi) ** 2
        else:
            temp_factor = 0

        # Water factor: direct proportion
        water_factor = water_availability_percent / 100

        # Combined effect (multiplicative)
        photosynthesis_rate = light_factor * co2_factor * temp_factor * water_factor

        return max(0, photosynthesis_rate)


class NutrientUptake:
    """Models nutrient absorption from soil"""

    @staticmethod
    def nutrient_availability(soil_nutrient: SoilNutrient, plant_demand: float) -> Dict:
        """
        Model nutrient availability and plant uptake.

        Args:
            soil_nutrient: Soil nutrient concentration
            plant_demand: Plant's nutrient demand

        Returns:
            Dict with uptake rate and limitation
        """
        uptake_potential = soil_nutrient.concentration_ppm * soil_nutrient.availability_percent

        if uptake_potential >= plant_demand:
            uptake_rate = plant_demand
            limitation = "None - demand met"
        else:
            uptake_rate = uptake_potential
            limitation = f"Deficient - only {uptake_rate / plant_demand:.0%} of demand available"

        return {
            "nutrient": soil_nutrient.nutrient_type.value,
            "soil_concentration_ppm": soil_nutrient.concentration_ppm,
            "availability_percent": soil_nutrient.availability_percent,
            "plant_demand": plant_demand,
            "actual_uptake_mg_per_day": uptake_rate,
            "limitation": limitation,
            "deficiency_symptoms": f"If insufficient {soil_nutrient.nutrient_type.value}"
        }

    @staticmethod
    def npk_requirements(plant_type: PlantType) -> Dict:
        """
        Get nitrogen, phosphorus, potassium requirements.

        Args:
            plant_type: Type of plant

        Returns:
            Dict with NPK ratios and requirements
        """
        if plant_type == PlantType.LEGUME:
            return {
                "plant_type": "Legume (nitrogen-fixing)",
                "nitrogen_percent": 3,
                "phosphorus_percent": 1,
                "potassium_percent": 2,
                "npk_ratio": "3:1:2",
                "note": "Nitrogen-fixing bacteria reduce N requirement"
            }
        else:  # Generic plant
            return {
                "plant_type": plant_type.value,
                "nitrogen_percent": 2,
                "phosphorus_percent": 0.5,
                "potassium_percent": 1,
                "npk_ratio": "2:0.5:1",
                "note": "Typical requirements for vegetative growth"
            }


class RootDevelopment:
    """Models root system development"""

    @staticmethod
    def root_architecture() -> Dict:
        """Describe root system architecture"""
        return {
            "fibrous_roots": {
                "structure": "Multiple fine roots of similar size",
                "examples": "Grasses, corn, wheat",
                "advantage": "Efficient nutrient absorption from soil surface",
                "root_hairs": "Increase surface area 5-20x"
            },
            "taproot": {
                "structure": "One main root with smaller branches",
                "examples": "Carrot, radish, legumes",
                "advantage": "Access deep water and nutrients",
                "penetration_depth_meters": 3
            },
            "root_hairs": {
                "structure": "Single-cell extensions from root epidermis",
                "density": "100-300 per mm of root length",
                "lifetime_days": 10,
                "function": "Primary site of water and nutrient absorption",
                "surface_area_increase": "13-17x"
            },
            "root_nodules": {
                "occurrence": "Legumes only",
                "symbiotic_bacteria": "Rhizobium, Bradyrhizobium",
                "function": "Nitrogen fixation: N2 → NH3",
                "benefit": "Reduces need for soil nitrogen"
            }
        }

    @staticmethod
    def root_water_uptake(
        root_surface_area_cm2: float,
        soil_water_potential_mpa: float,
        root_water_potential_mpa: float
    ) -> Dict:
        """
        Model water absorption by roots.

        Water moves from high to low water potential (across root cells).

        Args:
            root_surface_area_cm2: Effective root absorbing surface
            soil_water_potential_mpa: Soil water potential
            root_water_potential_mpa: Plant root water potential

        Returns:
            Dict with water absorption
        """
        water_potential_gradient = soil_water_potential_mpa - root_water_potential_mpa

        if water_potential_gradient > 0:
            water_can_move = True
            rate = max(0, water_potential_gradient * 10)  # Arbitrary rate constant
        else:
            water_can_move = False
            rate = 0

        return {
            "root_surface_area_cm2": root_surface_area_cm2,
            "soil_water_potential_mpa": soil_water_potential_mpa,
            "root_water_potential_mpa": root_water_potential_mpa,
            "water_potential_gradient": water_potential_gradient,
            "water_moves_inward": water_can_move,
            "water_uptake_rate": rate,
            "mechanism": "Water moves from high to low water potential",
            "soil_condition": "Waterlogged (>0 MPa)" if soil_water_potential_mpa > 0
                             else "Moist (-0.01 to -0.1 MPa)"
                             if -0.1 < soil_water_potential_mpa <= 0
                             else "Dry (< -1.5 MPa)"
        }


class StomatalRegulation:
    """Models stomatal opening and closing"""

    @staticmethod
    def stomatal_response(
        water_stress_percent: float,
        light_intensity_percent: float,
        co2_ppm: float,
        humidity_percent: float
    ) -> Dict:
        """
        Model stomatal conductance based on environmental factors.

        Stomata open: High light, low CO2, high water, high humidity
        Stomata close: Low light, high CO2, low water, low humidity

        Args:
            water_stress_percent: Water stress (0-100, where 100 = severe drought)
            light_intensity_percent: Light availability
            co2_ppm: CO2 concentration
            humidity_percent: Relative humidity

        Returns:
            Dict with stomatal aperture and gas exchange
        """
        # Water stress causes stomatal closure (ABA signaling)
        water_factor = (100 - water_stress_percent) / 100

        # Light opens stomata
        light_factor = light_intensity_percent / 100

        # CO2 closes stomata at high levels
        co2_factor = 1 / (1 + (co2_ppm / 400) ** 2)

        # Humidity affects evaporative demand
        humidity_factor = humidity_percent / 100

        # Combined stomatal conductance
        stomatal_conductance = 0.5 * (
            water_factor * 0.4 +
            light_factor * 0.3 +
            co2_factor * 0.2 +
            humidity_factor * 0.1
        )

        stomatal_conductance = min(1.0, max(0, stomatal_conductance))

        return {
            "water_stress_percent": water_stress_percent,
            "light_intensity_percent": light_intensity_percent,
            "co2_ppm": co2_ppm,
            "humidity_percent": humidity_percent,
            "stomatal_conductance": stomatal_conductance,
            "stomatal_aperture": "Open" if stomatal_conductance > 0.5 else "Closed",
            "gas_exchange_rate": stomatal_conductance * 100,
            "transpiration_rate": stomatal_conductance * 50,  # Relative units
            "co2_assimilation": stomatal_conductance * 30,  # Relative units
            "drought_response": "ABA hormone closes stomata to reduce water loss"
        }


class SeedGermination:
    """Models seed germination and seedling growth"""

    @staticmethod
    def germination_timeline(
        temperature_celsius: float,
        moisture_percent: float,
        oxygen_percent: float
    ) -> Dict:
        """
        Predict seed germination timeline based on conditions.

        Args:
            temperature_celsius: Soil temperature
            moisture_percent: Soil moisture (0-100%)
            oxygen_percent: Soil oxygen availability

        Returns:
            Dict with germination schedule
        """
        # Germination requirements
        optimal_temp = 20  # Celsius (varies by species)
        temp_factor = 1 - abs(temperature_celsius - optimal_temp) / 30  # Peak at 20°C
        temp_factor = max(0, temp_factor)

        moisture_factor = 0 if moisture_percent < 40 else 1 if moisture_percent > 70 else (moisture_percent - 40) / 30

        oxygen_factor = 0 if oxygen_percent < 5 else 1  # Need at least 5% O2

        # Combined effect on germination speed
        germination_rate = temp_factor * moisture_factor * oxygen_factor

        if germination_rate < 0.2:
            time_to_radicle_days = float('inf')
            status = "No germination - unfavorable conditions"
        elif germination_rate < 0.5:
            time_to_radicle_days = 14 / germination_rate
            status = "Slow germination"
        else:
            time_to_radicle_days = 7 / germination_rate
            status = "Normal germination"

        return {
            "temperature_celsius": temperature_celsius,
            "moisture_percent": moisture_percent,
            "oxygen_percent": oxygen_percent,
            "germination_status": status,
            "days_to_radicle_emergence": int(time_to_radicle_days) if time_to_radicle_days != float('inf') else "Never",
            "days_to_shoot_emergence": int(time_to_radicle_days + 3) if time_to_radicle_days != float('inf') else "Never",
            "optimal_conditions": "20-25°C, 60-80% moisture, well-oxygenated soil"
        }


class PlantPhysiology:
    """
    Complete plant physiology implementation based on Q80:31 and Q6:99.

    Implements:
    - Photosynthesis (light and dark reactions)
    - Nutrient uptake and requirements
    - Root system development
    - Stomatal regulation
    - Seed germination
    """

    def __init__(self):
        """Initialize plant physiology module"""
        self.photosynthesis = PhotosynthesisModel()
        self.nutrients = NutrientUptake()
        self.roots = RootDevelopment()
        self.stomata = StomatalRegulation()
        self.seeds = SeedGermination()
        logger.info("PlantPhysiology module initialized per Q80:31 and Q6:99")

    def photosynthesis(
        self,
        light_intensity_percent: float = 100,
        co2_level_ppm: float = 400,
        temperature_celsius: float = 25,
        water_availability_percent: float = 80
    ) -> Dict:
        """
        Calculate photosynthetic rate under given conditions.

        Args:
            light_intensity_percent: Light availability
            co2_level_ppm: CO2 concentration
            temperature_celsius: Temperature
            water_availability_percent: Water availability

        Returns:
            Dict with photosynthesis details
        """
        photosynthesis_rate = self.photosynthesis.photosynthesis_rate(
            light_intensity_percent,
            co2_level_ppm,
            temperature_celsius,
            water_availability_percent
        )

        light_reactions = self.photosynthesis.light_reactions(light_intensity_percent)
        dark_reactions = self.photosynthesis.dark_reactions(
            light_reactions["atp_production"],
            light_reactions["nadph_production"],
            co2_level_ppm
        )

        return {
            "photosynthesis_rate": photosynthesis_rate,
            "light_reactions": light_reactions,
            "dark_reactions": dark_reactions,
            "overall_equation": "6CO2 + 6H2O + light → C6H12O6 + 6O2",
            "limiting_factors": {
                "light_intensity": light_intensity_percent < 70,
                "co2_concentration": co2_level_ppm < 800,
                "temperature": temperature_celsius < 20 or temperature_celsius > 30,
                "water_availability": water_availability_percent < 50
            }
        }

    def nutrient_uptake(self, soil_nutrients: Dict[str, float]) -> Dict:
        """
        Calculate nutrient uptake from soil.

        Args:
            soil_nutrients: Dict mapping nutrient names to concentrations (ppm)

        Returns:
            Dict with uptake analysis
        """
        uptake_results = {}

        for nutrient_name, concentration in soil_nutrients.items():
            nutrient_type = NutrientType[nutrient_name.upper()]
            soil_nutrient = SoilNutrient(
                nutrient_type=nutrient_type,
                concentration_ppm=concentration,
                availability_percent=0.7,  # Only 70% available in typical soil
                uptake_rate_mg_per_day=concentration * 0.01  # Arbitrary rate
            )
            uptake_results[nutrient_name] = self.nutrients.nutrient_availability(soil_nutrient, 1.0)

        return uptake_results

    def root_system_development(self) -> Dict:
        """
        Get information about root system development.

        Returns:
            Dict with root architecture and function
        """
        return self.roots.root_architecture()

    def stomatal_regulation(
        self,
        water_stress_percent: float = 0,
        light_intensity_percent: float = 80,
        co2_ppm: float = 400,
        humidity_percent: float = 70
    ) -> Dict:
        """
        Calculate stomatal response to environmental conditions.

        Args:
            water_stress_percent: Water stress level
            light_intensity_percent: Light availability
            co2_ppm: CO2 concentration
            humidity_percent: Relative humidity

        Returns:
            Dict with stomatal conductance and gas exchange
        """
        return self.stomata.stomatal_response(
            water_stress_percent,
            light_intensity_percent,
            co2_ppm,
            humidity_percent
        )

    def seed_germination(
        self,
        temperature_celsius: float = 20,
        moisture_percent: float = 70,
        oxygen_percent: float = 20
    ) -> Dict:
        """
        Calculate seed germination timeline.

        Args:
            temperature_celsius: Soil temperature
            moisture_percent: Soil moisture
            oxygen_percent: Soil oxygen

        Returns:
            Dict with germination timeline
        """
        return self.seeds.germination_timeline(
            temperature_celsius,
            moisture_percent,
            oxygen_percent
        )


def main():
    """Example usage and demonstrations"""
    plants = PlantPhysiology()

    print("=" * 70)
    print("QURANIC PLANT PHYSIOLOGY (Q80:31, Q6:99)")
    print("Vegetation from Earth - Gardens with diverse crops")
    print("=" * 70)

    # Example 1: Photosynthesis
    print("\n1. PHOTOSYNTHESIS UNDER OPTIMAL CONDITIONS")
    print("-" * 70)
    photosynthesis = plants.photosynthesis(
        light_intensity_percent=100,
        co2_level_ppm=400,
        temperature_celsius=25,
        water_availability_percent=80
    )
    print(f"Photosynthesis rate: {photosynthesis['photosynthesis_rate']:.2f} (relative units)")
    print(f"Equation: {photosynthesis['overall_equation']}")
    print("Light reactions: H2O → O2 + ATP + NADPH")
    print("Dark reactions (Calvin cycle): CO2 → Glucose")

    # Example 2: Stomatal regulation under drought
    print("\n2. STOMATAL REGULATION - DROUGHT STRESS")
    print("-" * 70)
    stomata = plants.stomatal_regulation(
        water_stress_percent=80,
        light_intensity_percent=100,
        co2_ppm=400,
        humidity_percent=30
    )
    print(f"Water stress: {stomata['water_stress_percent']}%")
    print(f"Stomatal aperture: {stomata['stomatal_aperture']}")
    print(f"Gas exchange rate: {stomata['gas_exchange_rate']:.0f} (relative)")
    print(f"Transpiration rate: {stomata['transpiration_rate']:.0f} (relative)")

    # Example 3: Nutrient uptake
    print("\n3. NUTRIENT UPTAKE FROM SOIL (NPK)")
    print("-" * 70)
    soil_nutrients = {
        "nitrogen": 200,  # ppm
        "phosphorus": 50,
        "potassium": 100
    }
    uptake = plants.nutrient_uptake(soil_nutrients)
    for nutrient, result in uptake.items():
        print(f"{nutrient.upper():12s}: {result['soil_concentration_ppm']:5.0f} ppm → "
              f"{result['limitation']}")

    # Example 4: Seed germination
    print("\n4. SEED GERMINATION TIMELINE")
    print("-" * 70)
    germination = plants.seed_germination(
        temperature_celsius=22,
        moisture_percent=75,
        oxygen_percent=20
    )
    print(f"Status: {germination['germination_status']}")
    print(f"Days to root emergence: {germination['days_to_radicle_emergence']}")
    print(f"Days to shoot emergence: {germination['days_to_shoot_emergence']}")

    # Example 5: Root system
    print("\n5. ROOT SYSTEM ARCHITECTURE")
    print("-" * 70)
    roots = plants.root_system_development()
    for root_type, details in roots.items():
        print(f"{root_type.replace('_', ' ').title()}:")
        for key, value in details.items():
            if key not in ['structure', 'examples', 'advantage', 'benefit']:
                continue
            print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
