"""
Quranic Ecosystem Dynamics Module
Quranic Reference: Q16:8 (Diversity in Creation)
"And He has created the heavens and the earth with truth; and whenever He formeth
a creation He saith unto it: 'Be!' and it is. He doth bring forth grazing cattle."

Emphasis on diversity and its role in ecosystem stability.

Scientific accuracy: Based on population ecology and ecosystem science
"""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Tuple
import logging
import math


logger = logging.getLogger(__name__)


class TrophicLevel(Enum):
    """Trophic levels in food web"""
    PRODUCER = "producer"  # Plants, photosynthetic bacteria
    PRIMARY_CONSUMER = "primary_consumer"  # Herbivores
    SECONDARY_CONSUMER = "secondary_consumer"  # Carnivores
    TERTIARY_CONSUMER = "tertiary_consumer"  # Top predators
    DECOMPOSER = "decomposer"  # Bacteria, fungi


@dataclass
class Species:
    """Represents a species in ecosystem"""
    name: str
    common_name: str
    trophic_level: TrophicLevel
    initial_population: int
    birth_rate: float  # Per capita per year
    death_rate: float  # Per capita per year
    carrying_capacity: Optional[int] = None
    predators: List[str] = None
    prey: List[str] = None
    competition_coefficient: float = 0.0


@dataclass
class PopulationSnapshot:
    """Records population at a time point"""
    time_year: float
    species_name: str
    population_size: int
    growth_rate: float
    resources_available: float


@dataclass
class EnergyFlow:
    """Records energy transfer between trophic levels"""
    from_level: TrophicLevel
    to_level: TrophicLevel
    energy_calories: float
    efficiency_percent: float


class PopulationDynamics:
    """Models population changes over time"""

    @staticmethod
    def exponential_growth(
        initial_population: int,
        growth_rate: float,
        time_years: int
    ) -> List[PopulationSnapshot]:
        """
        Model exponential population growth.

        Nt = N0 * e^(rt)

        Args:
            initial_population: Starting population
            growth_rate: Per capita growth rate (r)
            time_years: Number of years to simulate

        Returns:
            List of population snapshots
        """
        snapshots = []

        for year in range(time_years + 1):
            # Exponential growth equation
            population = int(initial_population * math.exp(growth_rate * year))

            snapshots.append(PopulationSnapshot(
                time_year=year,
                species_name="Unknown species",
                population_size=population,
                growth_rate=growth_rate,
                resources_available=float('inf')  # Unlimited resources
            ))

        return snapshots

    @staticmethod
    def logistic_growth(
        initial_population: int,
        intrinsic_growth_rate: float,
        carrying_capacity: int,
        time_years: int
    ) -> List[PopulationSnapshot]:
        """
        Model logistic population growth with carrying capacity.

        dN/dt = rN(1 - N/K)
        Nt = K / (1 + ((K - N0) / N0) * e^(-rt))

        Args:
            initial_population: Starting population
            intrinsic_growth_rate: Intrinsic rate of increase (r)
            carrying_capacity: Population carrying capacity (K)
            time_years: Number of years to simulate

        Returns:
            List of population snapshots
        """
        snapshots = []
        r = intrinsic_growth_rate
        K = carrying_capacity
        N0 = initial_population

        for year in range(time_years + 1):
            # Logistic equation
            denominator = 1 + ((K - N0) / N0) * math.exp(-r * year)
            population = int(K / denominator)

            # Growth rate decreases as population approaches K
            current_growth_rate = r * (1 - population / K)

            snapshots.append(PopulationSnapshot(
                time_year=year,
                species_name="Unknown species",
                population_size=population,
                growth_rate=current_growth_rate,
                resources_available=100 * (1 - population / K)  # Percent available
            ))

        return snapshots

    @staticmethod
    def population_stability_analysis(
        population_size: int,
        carrying_capacity: int,
        intrinsic_growth_rate: float
    ) -> Dict:
        """
        Analyze population stability around carrying capacity.

        Args:
            population_size: Current population
            carrying_capacity: Carrying capacity
            intrinsic_growth_rate: Intrinsic growth rate

        Returns:
            Dict with stability analysis
        """
        if population_size > carrying_capacity:
            status = "Above carrying capacity - population will decline"
            expected_growth = negative
        elif population_size < carrying_capacity:
            status = "Below carrying capacity - population will grow"
            expected_growth = positive
        else:
            status = "At equilibrium"
            expected_growth = 0

        return {
            "population_size": population_size,
            "carrying_capacity": carrying_capacity,
            "population_ratio": population_size / carrying_capacity,
            "status": status,
            "intrinsic_growth_rate": intrinsic_growth_rate,
            "expected_growth_direction": "increasing" if expected_growth > 0 else "decreasing" if expected_growth < 0 else "stable"
        }


class PredatorPreyDynamics:
    """Models Lotka-Volterra predator-prey interactions"""

    @staticmethod
    def lotka_volterra_equations(
        prey_initial: int,
        predator_initial: int,
        prey_growth_rate: float,
        predator_efficiency: float,
        predation_rate: float,
        predator_death_rate: float,
        time_years: int = 20
    ) -> Tuple[List[Dict], List[Dict]]:
        """
        Simulate Lotka-Volterra predator-prey dynamics.

        dPrey/dt = r*Prey - a*Prey*Predator
        dPred/dt = e*a*Prey*Predator - d*Predator

        where:
        r = prey growth rate
        a = predation rate
        e = predator efficiency
        d = predator death rate

        Args:
            prey_initial: Initial prey population
            predator_initial: Initial predator population
            prey_growth_rate: Intrinsic prey growth rate (r)
            predator_efficiency: Efficiency of converting prey to predators (e)
            predation_rate: Predation rate coefficient (a)
            predator_death_rate: Predator death rate (d)
            time_years: Simulation duration

        Returns:
            Tuple of (prey_timeline, predator_timeline)
        """
        prey_timeline = []
        predator_timeline = []

        prey = prey_initial
        predator = predator_initial
        dt = 0.01  # Time step for numerical integration

        time = 0
        while time < time_years:
            # Lotka-Volterra differential equations
            dprey_dt = prey_growth_rate * prey - predation_rate * prey * predator
            dpred_dt = predator_efficiency * predation_rate * prey * predator - predator_death_rate * predator

            # Euler method integration
            prey += dprey_dt * dt
            predator += dpred_dt * dt

            # Prevent negative populations
            prey = max(0, prey)
            predator = max(0, predator)

            if int(time * 100) % 100 == 0:  # Record every year
                prey_timeline.append({
                    "year": time,
                    "population": int(prey),
                    "growth_rate": dprey_dt / prey if prey > 0 else 0
                })
                predator_timeline.append({
                    "year": time,
                    "population": int(predator),
                    "growth_rate": dpred_dt / predator if predator > 0 else 0
                })

            time += dt

        return (prey_timeline, predator_timeline)

    @staticmethod
    def predator_prey_equilibrium(
        prey_growth_rate: float,
        predator_efficiency: float,
        predation_rate: float,
        predator_death_rate: float
    ) -> Dict:
        """
        Calculate equilibrium populations in Lotka-Volterra system.

        Equilibrium occurs when dPrey/dt = 0 and dPred/dt = 0

        Args:
            prey_growth_rate: Intrinsic prey growth rate (r)
            predator_efficiency: Efficiency coefficient (e)
            predation_rate: Predation rate (a)
            predator_death_rate: Predator death rate (d)

        Returns:
            Dict with equilibrium populations
        """
        # At equilibrium:
        # Prey* = d / (e * a)
        # Predator* = r / a

        prey_equilibrium = predator_death_rate / (predator_efficiency * predation_rate)
        predator_equilibrium = prey_growth_rate / predation_rate

        return {
            "prey_equilibrium": int(prey_equilibrium),
            "predator_equilibrium": int(predator_equilibrium),
            "stability": "Oscillating - never truly reaches equilibrium",
            "cycle_characteristics": {
                "prey_leads_predator": True,
                "phase_lag_years": 0.25,
                "predator_peak_after_prey_peak": True,
                "predator_crash_causes_prey_recovery": True
            },
            "biological_interpretation": "Predators increase when prey abundant, "
                                        "then crash from starvation, allowing prey to recover"
        }


class FoodWebAnalysis:
    """Analyzes energy flow through food webs"""

    @staticmethod
    def energy_flow_efficiency() -> Dict:
        """
        Model energy flow efficiency between trophic levels.

        Typically 10-20% of energy transfers to next level.

        Returns:
            Dict with efficiency analysis
        """
        return {
            "primary_production": {
                "source": "Sun",
                "energy_joules": 1_000_000,
                "efficiency": "1-2% of incident solar radiation captured by plants",
                "description": "Photosynthesis converts light to chemical energy"
            },
            "trophic_level_1": {
                "level": "Producers (Plants)",
                "energy_joules": 100_000,
                "percentage_primary": "10%",
                "description": "Gross primary production available to herbivores"
            },
            "trophic_level_2": {
                "level": "Primary consumers (Herbivores)",
                "energy_joules": 10_000,
                "percentage_previous": "10%",
                "description": "Energy available to carnivores"
            },
            "trophic_level_3": {
                "level": "Secondary consumers (Carnivores)",
                "energy_joules": 1_000,
                "percentage_previous": "10%",
                "description": "Energy available to top predators"
            },
            "trophic_level_4": {
                "level": "Tertiary consumers (Apex predators)",
                "energy_joules": 100,
                "percentage_previous": "10%",
                "description": "Limit to food chains"
            },
            "pyramid_of_energy": "Energy decreases at each trophic level",
            "rule_of_10": "~10% energy transfer between levels"
        }

    @staticmethod
    def food_chain_structure(apex_predator: str) -> Dict:
        """
        Construct a sample food chain.

        Args:
            apex_predator: Name of top predator

        Returns:
            Dict with food chain structure
        """
        food_chains = {
            "Lion": {
                "food_chain": "Grass → Wildebeest → Lion",
                "trophic_levels": [
                    {"level": 1, "organism": "Grass", "type": "Producer"},
                    {"level": 2, "organism": "Wildebeest", "type": "Primary consumer"},
                    {"level": 3, "organism": "Lion", "type": "Secondary consumer"}
                ],
                "chain_length": 3,
                "apex_efficiency": 0.1 ** 2
            },
            "Eagle": {
                "food_chain": "Plants → Rodent → Eagle",
                "trophic_levels": [
                    {"level": 1, "organism": "Plants", "type": "Producer"},
                    {"level": 2, "organism": "Rodent", "type": "Primary consumer"},
                    {"level": 3, "organism": "Eagle", "type": "Secondary consumer"}
                ],
                "chain_length": 3,
                "apex_efficiency": 0.1 ** 2
            },
            "Shark": {
                "food_chain": "Phytoplankton → Zooplankton → Fish → Shark",
                "trophic_levels": [
                    {"level": 1, "organism": "Phytoplankton", "type": "Producer"},
                    {"level": 2, "organism": "Zooplankton", "type": "Primary consumer"},
                    {"level": 3, "organism": "Fish", "type": "Secondary consumer"},
                    {"level": 4, "organism": "Shark", "type": "Tertiary consumer"}
                ],
                "chain_length": 4,
                "apex_efficiency": 0.1 ** 3
            }
        }

        return food_chains.get(apex_predator, food_chains["Lion"])


class BiodiversityMetrics:
    """Calculates biodiversity indices"""

    @staticmethod
    def shannon_diversity_index(species_abundances: Dict[str, int]) -> float:
        """
        Calculate Shannon diversity index.

        H = -Σ(pi * ln(pi))
        where pi = proportion of species i

        Higher values indicate greater diversity.

        Args:
            species_abundances: Dict mapping species names to population counts

        Returns:
            Shannon diversity index (typically 0-5)
        """
        total = sum(species_abundances.values())

        if total == 0:
            return 0.0

        shannon_index = 0.0

        for abundance in species_abundances.values():
            if abundance > 0:
                pi = abundance / total
                shannon_index -= pi * math.log(pi)

        return shannon_index

    @staticmethod
    def species_richness(species_list: List[str]) -> int:
        """
        Calculate species richness (total number of species).

        Args:
            species_list: List of species

        Returns:
            Number of unique species
        """
        return len(set(species_list))

    @staticmethod
    def species_evenness(shannon_index: float, species_richness: int) -> float:
        """
        Calculate species evenness (Pielou's J).

        J = H / ln(S)
        where H = Shannon index, S = species richness

        Ranges 0-1: 0 = dominated by one species, 1 = all equally abundant

        Args:
            shannon_index: Shannon diversity index
            species_richness: Number of species

        Returns:
            Evenness index (0-1)
        """
        if species_richness <= 1:
            return 0.0

        return shannon_index / math.log(species_richness)


class EcosystemStability:
    """Analyzes ecosystem resilience to perturbations"""

    @staticmethod
    def stability_to_perturbation(
        biodiversity_level: float,
        species_count: int,
        perturbation_magnitude: float = 0.2
    ) -> Dict:
        """
        Analyze ecosystem stability in response to perturbation.

        Hypothesis: Higher biodiversity → Greater stability

        Args:
            biodiversity_level: Shannon diversity index (0-5)
            species_count: Number of species
            perturbation_magnitude: Magnitude of disturbance (0-1)

        Returns:
            Dict with stability analysis
        """
        # Stability improves with biodiversity
        # Resistance: ability to withstand perturbation
        # Resilience: ability to recover from perturbation

        resistance = 1 - (perturbation_magnitude * (1 - biodiversity_level / 5))
        recovery_rate = 0.5 + (biodiversity_level / 5) * 0.5  # Faster recovery with more diversity
        time_to_recovery_years = max(1, 10 / recovery_rate)

        return {
            "biodiversity_level": biodiversity_level,
            "species_count": species_count,
            "perturbation_magnitude": perturbation_magnitude,
            "resistance_to_disturbance": resistance,
            "recovery_rate_per_year": recovery_rate,
            "time_to_recovery_years": time_to_recovery_years,
            "stability_interpretation": "Higher biodiversity increases ecosystem stability",
            "mechanism": [
                "Functional redundancy: multiple species fill same role",
                "Niche partitioning: species use different resources",
                "Insurance effect: diversity buffers against species loss"
            ]
        }


class EcosystemDynamics:
    """
    Complete ecosystem dynamics implementation based on Q16:8.

    Implements:
    - Population dynamics (logistic growth)
    - Predator-prey interactions (Lotka-Volterra)
    - Food web energy flow
    - Biodiversity metrics
    - Ecosystem stability analysis
    """

    def __init__(self):
        """Initialize ecosystem dynamics module"""
        self.population = PopulationDynamics()
        self.predator_prey = PredatorPreyDynamics()
        self.food_web = FoodWebAnalysis()
        self.biodiversity = BiodiversityMetrics()
        self.stability = EcosystemStability()
        logger.info("EcosystemDynamics module initialized per Q16:8")

    def population_dynamics(
        self,
        species_name: str,
        initial_pop: int,
        birth_rate: float,
        death_rate: float,
        carrying_capacity: Optional[int] = None,
        years: int = 20
    ) -> Dict:
        """
        Model population dynamics for a species.

        Args:
            species_name: Name of species
            initial_pop: Initial population
            birth_rate: Birth rate per individual
            death_rate: Death rate per individual
            carrying_capacity: Environmental carrying capacity
            years: Years to simulate

        Returns:
            Dict with population timeline
        """
        growth_rate = birth_rate - death_rate

        if carrying_capacity is None:
            # Exponential growth
            snapshots = self.population.exponential_growth(initial_pop, growth_rate, years)
            model_type = "Exponential growth (unlimited resources)"
        else:
            # Logistic growth
            snapshots = self.population.logistic_growth(
                initial_pop,
                growth_rate,
                carrying_capacity,
                years
            )
            model_type = "Logistic growth (limited resources)"

        return {
            "species": species_name,
            "initial_population": initial_pop,
            "birth_rate": birth_rate,
            "death_rate": death_rate,
            "net_growth_rate": growth_rate,
            "carrying_capacity": carrying_capacity,
            "model_type": model_type,
            "timeline": [
                {"year": s.time_year, "population": s.population_size, "growth_rate": s.growth_rate}
                for s in snapshots
            ]
        }

    def predator_prey_interaction(
        self,
        prey_name: str = "Rabbit",
        predator_name: str = "Fox",
        prey_initial: int = 1000,
        predator_initial: int = 50,
        years: int = 20
    ) -> Dict:
        """
        Simulate predator-prey population cycles.

        Args:
            prey_name: Name of prey species
            predator_name: Name of predator species
            prey_initial: Initial prey population
            predator_initial: Initial predator population
            years: Years to simulate

        Returns:
            Dict with predator and prey timelines
        """
        # Lotka-Volterra parameters (typical values)
        prey_growth_rate = 1.0  # Annual growth rate
        predator_efficiency = 0.2  # Efficiency of converting prey to predators
        predation_rate = 0.002  # Predation coefficient
        predator_death_rate = 0.3  # Predator death rate

        prey_timeline, predator_timeline = self.predator_prey.lotka_volterra_equations(
            prey_initial,
            predator_initial,
            prey_growth_rate,
            predator_efficiency,
            predation_rate,
            predator_death_rate,
            years
        )

        equilibrium = self.predator_prey.predator_prey_equilibrium(
            prey_growth_rate,
            predator_efficiency,
            predation_rate,
            predator_death_rate
        )

        return {
            "prey_species": prey_name,
            "predator_species": predator_name,
            "prey_timeline": prey_timeline,
            "predator_timeline": predator_timeline,
            "equilibrium": equilibrium,
            "cycle_characteristics": "10-year cycles are typical in nature"
        }

    def food_web_analysis(self, ecosystem_type: str = "savanna") -> Dict:
        """
        Analyze energy flow through a food web.

        Args:
            ecosystem_type: Type of ecosystem (savanna, forest, etc.)

        Returns:
            Dict with food web energy analysis
        """
        energy_flow = self.food_web.energy_flow_efficiency()
        food_chain = self.food_web.food_chain_structure("Lion")

        return {
            "ecosystem": ecosystem_type,
            "energy_flow_efficiency": energy_flow,
            "example_food_chain": food_chain,
            "pyramid_of_biomass": "Biomass decreases at each trophic level",
            "trophic_levels": 3,
            "limitation": "Typically max 4-5 trophic levels (energy loss)"
        }

    def biodiversity_index(self, species_abundances: Dict[str, int]) -> Dict:
        """
        Calculate biodiversity metrics for a community.

        Args:
            species_abundances: Dict of species and their populations

        Returns:
            Dict with biodiversity indices
        """
        shannon = self.biodiversity.shannon_diversity_index(species_abundances)
        richness = self.biodiversity.species_richness(list(species_abundances.keys()))
        evenness = self.biodiversity.species_evenness(shannon, richness)

        return {
            "species_abundances": species_abundances,
            "species_richness": richness,
            "shannon_diversity_index": shannon,
            "pielou_evenness": evenness,
            "interpretation": {
                "shannon_index": "Higher indicates greater diversity",
                "evenness": "Higher indicates more equal species abundance",
                "combined": "High richness + high evenness = maximum biodiversity"
            }
        }

    def ecosystem_stability(
        self,
        biodiversity_level: float,
        species_count: int,
        perturbation_magnitude: float = 0.2
    ) -> Dict:
        """
        Analyze ecosystem resilience to disturbance.

        Args:
            biodiversity_level: Shannon diversity index
            species_count: Number of species
            perturbation_magnitude: Magnitude of disturbance

        Returns:
            Dict with stability analysis
        """
        stability_analysis = self.stability.stability_to_perturbation(
            biodiversity_level,
            species_count,
            perturbation_magnitude
        )

        return {
            "stability_analysis": stability_analysis,
            "quranic_basis": "Q16:8 - Diversity in creation increases stability",
            "principle": "More diverse ecosystems recover faster from disturbances"
        }


def main():
    """Example usage and demonstrations"""
    ecosystem = EcosystemDynamics()

    print("=" * 70)
    print("QURANIC ECOSYSTEM DYNAMICS (Q16:8 - Diversity in Creation)")
    print("=" * 70)

    # Example 1: Population dynamics
    print("\n1. LOGISTIC POPULATION GROWTH")
    print("-" * 70)
    pop_dynamics = ecosystem.population_dynamics(
        species_name="Deer",
        initial_pop=100,
        birth_rate=0.5,
        death_rate=0.1,
        carrying_capacity=1000,
        years=20
    )
    print(f"Species: {pop_dynamics['species']}")
    print(f"Carrying capacity: {pop_dynamics['carrying_capacity']}")
    timeline = pop_dynamics['timeline']
    for year in [0, 5, 10, 15, 20]:
        if year < len(timeline):
            pop = timeline[year]['population']
            print(f"  Year {year:2d}: {pop:6d} individuals")

    # Example 2: Predator-prey cycles
    print("\n2. PREDATOR-PREY CYCLES (Lotka-Volterra)")
    print("-" * 70)
    pp_dynamics = ecosystem.predator_prey_interaction(
        prey_name="Rabbit",
        predator_name="Fox",
        prey_initial=1000,
        predator_initial=50,
        years=20
    )
    print(f"Prey: {pp_dynamics['prey_species']}")
    print(f"Predator: {pp_dynamics['predator_species']}")
    print("Sample timeline:")
    for i in [0, 5, 10, 15]:
        if i < len(pp_dynamics['prey_timeline']):
            year = pp_dynamics['prey_timeline'][i]['year']
            prey_pop = pp_dynamics['prey_timeline'][i]['population']
            pred_pop = pp_dynamics['predator_timeline'][i]['population']
            print(f"  Year {year:4.1f}: Prey={prey_pop:6d}, Predators={pred_pop:4d}")

    # Example 3: Biodiversity
    print("\n3. BIODIVERSITY METRICS")
    print("-" * 70)
    species_abundances = {
        "Lions": 50,
        "Zebras": 5000,
        "Wildebeest": 8000,
        "Gazelles": 3000,
        "Hyenas": 200,
    }
    biodiversity = ecosystem.biodiversity_index(species_abundances)
    print(f"Species richness: {biodiversity['species_richness']}")
    print(f"Shannon diversity: {biodiversity['shannon_diversity_index']:.2f}")
    print(f"Evenness (Pielou's J): {biodiversity['pielou_evenness']:.2f}")

    # Example 4: Ecosystem stability
    print("\n4. ECOSYSTEM STABILITY")
    print("-" * 70)
    stability = ecosystem.ecosystem_stability(
        biodiversity_level=2.5,
        species_count=5,
        perturbation_magnitude=0.3
    )
    print(f"Resistance to disturbance: {stability['stability_analysis']['resistance_to_disturbance']:.0%}")
    print(f"Time to recovery: {stability['stability_analysis']['time_to_recovery_years']:.1f} years")
    print(f"Principle: {stability['quranic_basis']}")


if __name__ == "__main__":
    main()
