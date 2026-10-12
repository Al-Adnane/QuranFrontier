"""
Agriculture Pest Population Module - Quranic Principles
=====================================================
Implements pest management from Quranic ecological references.

Quranic References:
- Q105: "Al-Fil (The Elephant)" - External forces destroying crops
- Q16:80-81: Beasts and beneficial creatures in balance
- Q22:18: All creatures subject to Allah's balance
- Q31:20: Creating balance in nature ("And perfected His favors upon you")

This module covers population dynamics (Lotka-Volterra), integrated pest
management, pesticide efficacy, and resistance development.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
import math


@dataclass
class PopulationData:
    """Population specification"""
    species: str
    initial_population: float
    birth_rate: float  # Per individual per day
    death_rate: float
    generation_time: float  # Days


class PestPopulationDynamics:
    """
    Pest population management based on Quranic ecological balance.

    References:
    - Q105: External pest destruction
    - Q31:20: Natural balance and equilibrium
    - Q16:80-81: Beneficial and harmful creatures
    """

    # Pest species characteristics (daily rates)
    PEST_SPECIES = {
        "aphid": {
            "birth_rate": 0.15,  # per individual per day
            "death_rate": 0.05,
            "generation_time": 5,  # days
            "crop_damage_percent_per_1000": 15,
            "predator_sensitivity": 0.8  # 0-1, higher = more vulnerable
        },
        "locust": {
            "birth_rate": 0.10,
            "death_rate": 0.02,
            "generation_time": 30,
            "crop_damage_percent_per_1000": 50,
            "predator_sensitivity": 0.6
        },
        "mites": {
            "birth_rate": 0.20,
            "death_rate": 0.08,
            "generation_time": 3,
            "crop_damage_percent_per_1000": 20,
            "predator_sensitivity": 0.7
        },
        "beetles": {
            "birth_rate": 0.05,
            "death_rate": 0.02,
            "generation_time": 40,
            "crop_damage_percent_per_1000": 25,
            "predator_sensitivity": 0.5
        },
        "caterpillars": {
            "birth_rate": 0.12,
            "death_rate": 0.04,
            "generation_time": 20,
            "crop_damage_percent_per_1000": 30,
            "predator_sensitivity": 0.75
        }
    }

    # Natural enemies
    NATURAL_ENEMIES = {
        "ladybugs": {"daily_predation": 50},  # Pests consumed per day
        "parasitic_wasps": {"daily_predation": 30},
        "spiders": {"daily_predation": 40},
        "ground_beetles": {"daily_predation": 25}
    }

    def __init__(self):
        """Initialize pest population framework"""
        self.population_history = {}

    def population_growth(self, pest_name: str, initial_population: float,
                         days: int, birth_rate: float = None,
                         death_rate: float = None) -> Dict:
        """
        Model population growth (exponential and logistic).

        Exponential: P(t) = P₀ × e^((b-d)×t)
        Logistic: dP/dt = r×P×(1 - P/K)

        Args:
            pest_name: Pest species name
            initial_population: Starting population (individuals per m²)
            days: Time period in days
            birth_rate: Birth rate per individual per day (if None, use species default)
            death_rate: Death rate per individual per day

        Returns:
            Population growth analysis

        Reference: Q105 - Controlling pest invasions
        """
        if pest_name not in self.PEST_SPECIES:
            raise ValueError(f"Pest '{pest_name}' not found")

        pest = self.PEST_SPECIES[pest_name]

        if birth_rate is None:
            birth_rate = pest["birth_rate"]
        if death_rate is None:
            death_rate = pest["death_rate"]

        # Intrinsic rate of increase
        intrinsic_rate = birth_rate - death_rate

        # Exponential growth
        exponential_population = initial_population * math.exp(intrinsic_rate * days)

        # Carrying capacity (limited by resources)
        # Typically stabilizes when resources constrained
        carrying_capacity = 1000 * (initial_population / 10) if initial_population > 0 else 1000

        # Logistic growth (more realistic)
        # dP/dt = rP(1 - P/K)
        # Solution: P(t) = K / (1 + (K-P₀)/P₀ × e^(-rt))

        if initial_population < carrying_capacity:
            logistic_population = (carrying_capacity /
                                  (1 + ((carrying_capacity - initial_population) /
                                       initial_population) *
                                  math.exp(-intrinsic_rate * days)))
        else:
            logistic_population = initial_population

        # Growth pattern assessment
        if intrinsic_rate > 0.05:
            growth_rate_category = "Rapid exponential"
        elif intrinsic_rate > 0.02:
            growth_rate_category = "Moderate growth"
        elif intrinsic_rate > 0:
            growth_rate_category = "Slow growth"
        elif intrinsic_rate == 0:
            growth_rate_category = "Stable (equilibrium)"
        else:
            growth_rate_category = "Declining"

        # Doubling time (if exponential)
        if intrinsic_rate > 0:
            doubling_time = math.log(2) / intrinsic_rate
        else:
            doubling_time = float('inf')

        # Population density assessment
        if logistic_population < 50:
            density_status = "Low - below economic threshold"
        elif logistic_population < 200:
            density_status = "Moderate - approaching threshold"
        elif logistic_population < 500:
            density_status = "High - above threshold"
        else:
            density_status = "Very high - outbreak condition"

        return {
            "pest": pest_name,
            "initial_population_m2": initial_population,
            "days_elapsed": days,
            "birth_rate_per_individual_day": birth_rate,
            "death_rate_per_individual_day": death_rate,
            "intrinsic_rate_increase": round(intrinsic_rate, 3),
            "growth_rate_category": growth_rate_category,
            "doubling_time_days": round(doubling_time, 1) if doubling_time != float('inf') else "N/A",
            "exponential_population_m2": round(exponential_population, 0),
            "carrying_capacity_m2": round(carrying_capacity, 0),
            "logistic_population_m2": round(logistic_population, 0),
            "population_density_status": density_status,
            "percent_carrying_capacity": round((logistic_population / carrying_capacity) * 100, 1)
        }

    def natural_enemy_effects(self, pest_name: str, initial_pest_population: float,
                             predator_name: str, predator_population: float,
                             days: int) -> Dict:
        """
        Model predator-prey dynamics (Lotka-Volterra).

        Prey: dH/dt = aH - bHP
        Predator: dP/dt = dbHP - cP

        Where H = prey (pests), P = predators

        Args:
            pest_name: Pest species
            initial_pest_population: Initial pest count per m²
            predator_name: Natural enemy name
            predator_population: Predator population per m²
            days: Time period in days

        Returns:
            Predator-prey dynamics analysis

        Reference: Q31:20 - Natural balance preservation
        """
        if pest_name not in self.PEST_SPECIES:
            raise ValueError(f"Pest '{pest_name}' not found")
        if predator_name not in self.NATURAL_ENEMIES:
            raise ValueError(f"Predator '{predator_name}' not found")

        pest = self.PEST_SPECIES[pest_name]
        predator = self.NATURAL_ENEMIES[predator_name]

        # Lotka-Volterra parameters (simplified for daily time step)
        a = pest["birth_rate"]  # Prey growth rate
        b = pest["predator_sensitivity"] * 0.001  # Predation coefficient
        c = 0.05  # Predator death rate (absence of prey)
        d = 0.5  # Predator efficiency converting prey to offspring

        # Simplified daily update
        pest_population = initial_pest_population
        pred_population = predator_population
        pest_history = [pest_population]
        pred_history = [pred_population]

        for day in range(days):
            # Predation effect
            predation = b * pest_population * pred_population * predator["daily_predation"]

            # Update populations
            new_pest = pest_population + (a * pest_population) - predation
            new_pred = pred_population + (d * predation) - (c * pred_population)

            new_pest = max(0, new_pest)
            new_pred = max(0, new_pred)

            pest_population = new_pest
            pred_population = new_pred

            pest_history.append(pest_population)
            pred_history.append(pred_population)

        # Analysis
        pest_reduction_percent = ((initial_pest_population - pest_population) /
                                 initial_pest_population * 100) if initial_pest_population > 0 else 0

        # Equilibrium (if stable)
        if len(pest_history) > 10:
            recent_pest_avg = sum(pest_history[-10:]) / 10
            recent_pred_avg = sum(pred_history[-10:]) / 10
        else:
            recent_pest_avg = pest_population
            recent_pred_avg = pred_population

        # Control effectiveness
        if pest_reduction_percent > 80:
            effectiveness = "Excellent"
        elif pest_reduction_percent > 60:
            effectiveness = "Good"
        elif pest_reduction_percent > 40:
            effectiveness = "Moderate"
        else:
            effectiveness = "Limited"

        return {
            "pest": pest_name,
            "predator": predator_name,
            "initial_pest_population_m2": initial_pest_population,
            "initial_predator_population_m2": predator_population,
            "days_elapsed": days,
            "final_pest_population_m2": round(pest_population, 0),
            "final_predator_population_m2": round(pred_population, 0),
            "pest_reduction_percent": round(pest_reduction_percent, 1),
            "equilibrium_pest_level_m2": round(recent_pest_avg, 0),
            "equilibrium_predator_level_m2": round(recent_pred_avg, 0),
            "control_effectiveness": effectiveness,
            "biological_control_status": "Population controlled" if pest_reduction_percent > 70 else "Partial control" if pest_reduction_percent > 40 else "Ineffective"
        }

    def pesticide_efficacy(self, pest_name: str, initial_pest_population: float,
                          application_rate: float, pest_sensitivity: float = None,
                          days: int = 7) -> Dict:
        """
        Analyze pesticide effectiveness and population recovery.

        Mortality = 1 - (1/(1 + (application_rate × sensitivity)))

        Args:
            pest_name: Pest species
            initial_pest_population: Initial pest density
            application_rate: Amount of pesticide applied (arbitrary units)
            pest_sensitivity: Sensitivity to pesticide (if None, use species typical)
            days: Recovery period in days

        Returns:
            Pesticide efficacy analysis

        Reference: Q105 - External control of pest invasions
        """
        if pest_name not in self.PEST_SPECIES:
            raise ValueError(f"Pest '{pest_name}' not found")

        pest = self.PEST_SPECIES[pest_name]

        # Default sensitivity (varies by pesticide-pest combination)
        if pest_sensitivity is None:
            pest_sensitivity = 0.8

        # Dose-response curve (sigmoid)
        mortality_rate = 1 / (1 + math.exp(-(application_rate - 2) * pest_sensitivity))

        # Immediate kill
        survivors = initial_pest_population * (1 - mortality_rate)

        # Recovery (assuming residual activity decays over 7-14 days)
        residual_days = min(days, 14)
        residual_activity = max(0, 1 - (days / 14))  # Activity decreases to 0 over 14 days

        # Post-treatment population growth with residual pesticide
        b_net = pest["birth_rate"] * (1 - residual_activity * 0.7)  # Reduced growth
        d_net = pest["death_rate"] + (residual_activity * 0.2)  # Increased death

        intrinsic_rate = b_net - d_net
        recovery_population = survivors * math.exp(intrinsic_rate * days)

        # Time to reach economic threshold (100 pests/m²)
        economic_threshold = 100
        if intrinsic_rate > 0 and survivors < economic_threshold:
            time_to_threshold = math.log(economic_threshold / survivors) / intrinsic_rate if survivors > 0 else 0
        else:
            time_to_threshold = float('inf')

        # Application cost vs benefit (simplified)
        cost_per_application = application_rate * 10  # Arbitrary units
        crop_damage_prevented = (initial_pest_population - survivors) * pest["crop_damage_percent_per_1000"] / 1000
        benefit_to_cost_ratio = crop_damage_prevented / (cost_per_application + 0.1)

        return {
            "pest": pest_name,
            "initial_population_m2": initial_pest_population,
            "application_rate": application_rate,
            "pest_sensitivity": pest_sensitivity,
            "mortality_rate_percent": round(mortality_rate * 100, 1),
            "survivors_m2": round(survivors, 0),
            "residual_activity_percent": round(residual_activity * 100, 1),
            "recovery_period_days": days,
            "recovered_population_m2": round(recovery_population, 0),
            "population_at_threshold_days": round(time_to_threshold, 1) if time_to_threshold != float('inf') else "> 30 days",
            "below_threshold_status": "Yes" if recovery_population < economic_threshold else "No",
            "cost_per_application_units": cost_per_application,
            "crop_damage_prevented_percent": round(crop_damage_prevented, 1),
            "benefit_to_cost_ratio": round(benefit_to_cost_ratio, 1),
            "application_recommendation": "Effective and economical" if benefit_to_cost_ratio > 1.5 else "Marginal" if benefit_to_cost_ratio > 1.0 else "Not economical"
        }

    def integrated_pest_management(self, pest_name: str, initial_population: float,
                                  cultural_practice: str = "none",
                                  biological_control: str = None,
                                  pesticide_use: bool = False) -> Dict:
        """
        Develop integrated pest management (IPM) strategy.

        Args:
            pest_name: Pest species
            initial_population: Initial population density
            cultural_practice: 'rotation', 'resistant_variety', 'sanitation', 'none'
            biological_control: Predator species name (if applicable)
            pesticide_use: Whether to include chemical control

        Returns:
            Integrated pest management recommendation

        Reference: Q31:20 - Balanced ecosystem management
        """
        if pest_name not in self.PEST_SPECIES:
            raise ValueError(f"Pest '{pest_name}' not found")

        strategies = []
        effectiveness_scores = []

        # Cultural control
        cultural_effectiveness = {
            "rotation": 0.25,
            "resistant_variety": 0.35,
            "sanitation": 0.20,
            "none": 0
        }
        cultural_effect = cultural_effectiveness.get(cultural_practice, 0)
        if cultural_effect > 0:
            strategies.append(f"Cultural: {cultural_practice} ({cultural_effect*100:.0f}% reduction)")
            effectiveness_scores.append(cultural_effect)

        # Biological control
        biological_effect = 0
        if biological_control:
            bio_result = self.natural_enemy_effects(pest_name, initial_population,
                                                   biological_control, 10, 30)
            biological_effect = bio_result["pest_reduction_percent"] / 100
            strategies.append(f"Biological: {biological_control} ({bio_result['pest_reduction_percent']:.0f}% reduction)")
            effectiveness_scores.append(biological_effect)

        # Chemical control
        chemical_effect = 0
        if pesticide_use:
            chem_result = self.pesticide_efficacy(pest_name, initial_population, 3.0)
            chemical_effect = chem_result["mortality_rate_percent"] / 100
            strategies.append(f"Chemical: Pesticide ({chem_result['mortality_rate_percent']:.0f}% mortality)")
            effectiveness_scores.append(chemical_effect)

        # Combined effectiveness (not additive, uses multiplicative model)
        combined_survival = 1.0
        for effect in effectiveness_scores:
            combined_survival *= (1 - effect)

        total_effectiveness = 1 - combined_survival

        # Final population
        final_population = initial_population * combined_survival

        # IPM quality assessment
        ipm_cost = len(strategies) * 5  # Cost increases with strategies

        if total_effectiveness > 0.8:
            ipm_quality = "Excellent - High effectiveness"
        elif total_effectiveness > 0.6:
            ipm_quality = "Good - Adequate control"
        elif total_effectiveness > 0.4:
            ipm_quality = "Moderate - Supplemental measures needed"
        else:
            ipm_quality = "Poor - Inadequate control"

        return {
            "pest": pest_name,
            "initial_population_m2": initial_population,
            "ipm_strategies": strategies,
            "cultural_practice": cultural_practice,
            "biological_control_agent": biological_control,
            "chemical_control_used": pesticide_use,
            "total_effectiveness_percent": round(total_effectiveness * 100, 1),
            "final_population_m2": round(final_population, 0),
            "ipm_quality": ipm_quality,
            "estimated_cost_relative": ipm_cost,
            "ecosystem_impact": "Minimal - sustainable approach" if biological_control else "Moderate - consider biological options",
            "recommendation": "Implement multiple strategies for sustainable control"
        }

    def resistance_development(self, pest_name: str, pesticide_application_years: int,
                             application_frequency: float = 2.0,
                             initial_resistance_frequency: float = 0.001) -> Dict:
        """
        Model pesticide resistance development over time.

        Resistance frequency increases when pesticide use continuous (selection pressure).

        Args:
            pest_name: Pest species
            pesticide_application_years: Years of continuous pesticide use
            application_frequency: Applications per growing season
            initial_resistance_frequency: Starting frequency of resistant alleles

        Returns:
            Resistance development analysis

        Reference: Q22:18 - Natural adaptation and evolution
        """
        if pest_name not in self.PEST_SPECIES:
            raise ValueError(f"Pest '{pest_name}' not found")

        pest = self.PEST_SPECIES[pest_name]

        # Resistance gene frequency increase under selection
        # Using simplified Hardy-Weinberg with selection
        s = 0.5  # Selection coefficient (selection strength)
        resistance_freq = initial_resistance_frequency

        # Annual applications
        total_applications = pesticide_application_years * application_frequency

        # Resistance frequency change per application
        for year in range(pesticide_application_years):
            for app in range(int(application_frequency)):
                # Selection pressure increases frequency
                resistance_freq = resistance_freq * (1 + s)
                # Equilibrium caps frequency
                resistance_freq = min(resistance_freq, 0.99)

        # Resistance phenotype frequency (assuming recessive resistance)
        resistant_individuals = resistance_freq ** 2 * 100

        # Control failure risk assessment
        if resistant_individuals < 1:
            control_status = "Effective - minimal resistance"
        elif resistant_individuals < 5:
            control_status = "Declining effectiveness - early resistance"
        elif resistant_individuals < 20:
            control_status = "Reduced effectiveness - significant resistance"
        else:
            control_status = "Failure - widespread resistance"

        # Resistance management recommendations
        recommendations = []
        if pesticide_application_years > 5:
            recommendations.append("Rotate pesticide classes annually")
        if application_frequency > 1.5:
            recommendations.append("Reduce application frequency")
        if resistant_individuals > 10:
            recommendations.append("Switch to alternative chemistry or IPM")

        if not recommendations:
            recommendations = ["Continue current management"]

        return {
            "pest": pest_name,
            "years_of_continuous_use": pesticide_application_years,
            "applications_per_season": application_frequency,
            "total_applications": int(total_applications),
            "initial_resistance_allele_frequency": initial_resistance_frequency,
            "current_resistance_allele_frequency": round(resistance_freq, 4),
            "resistant_individuals_percent": round(resistant_individuals, 2),
            "control_status": control_status,
            "resistance_management_actions": recommendations,
            "recommendation_priority": "Urgent" if resistant_individuals > 20 else "Important" if resistant_individuals > 5 else "Monitor"
        }


def demonstrate_population_growth():
    """Demonstrate pest population growth - Q105"""
    dynamics = PestPopulationDynamics()

    print("=" * 60)
    print("Q105 PEST POPULATION DYNAMICS")
    print("=" * 60)

    result = dynamics.population_growth("aphid", initial_population=10, days=30)

    print(f"Pest: {result['pest'].upper()}")
    print(f"Initial Population: {result['initial_population_m2']:.0f} /m²")
    print(f"Days Elapsed: {result['days_elapsed']}")
    print(f"Growth Rate: {result['growth_rate_category']}")
    print(f"Final Population: {result['logistic_population_m2']:.0f} /m²")
    print(f"Density Status: {result['population_density_status']}")
    print()


def demonstrate_ipm():
    """Demonstrate integrated pest management"""
    dynamics = PestPopulationDynamics()

    print("=" * 60)
    print("INTEGRATED PEST MANAGEMENT (IPM)")
    print("=" * 60)

    result = dynamics.integrated_pest_management(
        "aphid",
        initial_population=200,
        cultural_practice="resistant_variety",
        biological_control="ladybugs",
        pesticide_use=False
    )

    print(f"Pest: {result['pest'].upper()}")
    print(f"Strategies Applied:")
    for strategy in result['ipm_strategies']:
        print(f"  - {strategy}")
    print(f"Total Effectiveness: {result['total_effectiveness_percent']:.1f}%")
    print(f"Final Population: {result['final_population_m2']:.0f} /m²")
    print(f"Quality: {result['ipm_quality']}")
    print()


if __name__ == "__main__":
    demonstrate_population_growth()
    demonstrate_ipm()
