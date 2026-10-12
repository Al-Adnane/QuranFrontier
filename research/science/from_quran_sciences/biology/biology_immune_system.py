"""
Quranic Immune System Module
Quranic Reference: Q16:78 (Faculties of Perception)
"And Allah has brought you forth from the wombs of your mothers not knowing
anything, and He gave you hearing and sight and intellect that you might give thanks."

These faculties (hearing, sight, intellect) are analogous to immune system sensors
that perceive and respond to threats.

Scientific accuracy: Based on modern immunology and cellular biology
"""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import logging


logger = logging.getLogger(__name__)


class PathogenType(Enum):
    """Types of pathogens that trigger immune response"""
    BACTERIA = "bacteria"
    VIRUS = "virus"
    FUNGI = "fungi"
    PARASITE = "parasite"
    TOXIN = "toxin"


class ImmuneComponentType(Enum):
    """Major components of immune response"""
    INNATE = "innate"
    ADAPTIVE = "adaptive"
    REGULATORY = "regulatory"


@dataclass
class Pathogen:
    """Represents a pathogenic organism"""
    name: str
    pathogen_type: PathogenType
    virulence: float  # 0.0 to 1.0
    size_micrometers: float
    replication_rate: float  # Copies per hour
    immunogenicity: float  # Ability to trigger immune response


@dataclass
class Antigen:
    """Represents an antigenic epitope"""
    name: str
    molecular_weight: float  # Daltons
    epitope_sequence: str
    immunogenicity: float  # 0.0 to 1.0
    source_pathogen: str


@dataclass
class Antibody:
    """Represents an immunoglobulin (antibody)"""
    name: str
    isotype: str  # IgG, IgM, IgA, IgE, IgD
    epitope_specificity: str
    affinity_constant: float  # Lower = stronger binding
    neutralizing_ability: float  # 0.0 to 1.0
    serum_half_life_days: float


@dataclass
class ImmuneMechanismResult:
    """Result of an immune mechanism"""
    mechanism_name: str
    pathogen_eliminated: int
    antibodies_produced: int
    memory_cells_created: int
    duration_hours: float
    effectiveness: float  # 0.0 to 1.0


class InnateImmunity:
    """Models innate (non-specific) immune mechanisms"""

    @staticmethod
    def physical_barriers() -> Dict:
        """Model physical barrier defenses"""
        return {
            "skin": {
                "thickness_micrometers": 2000,
                "renewal_cycle_days": 28,
                "pathogen_exclusion_rate": 0.99,
                "description": "Primary barrier against bacterial entry"
            },
            "mucous_membranes": {
                "coverage": "Respiratory, GI, urinary tracts",
                "pathogen_exclusion_rate": 0.95,
                "renewal_cycle_hours": 24,
                "description": "Secretes lysozyme and antimicrobial peptides"
            },
            "gastric_acid": {
                "pH": 1.5,
                "pathogen_killing_rate": 0.99,
                "description": "Denatures proteins and kills most bacteria"
            },
            "cilia": {
                "location": "Respiratory epithelium",
                "beat_frequency_hz": 15,
                "particle_clearance_rate": 0.95,
                "description": "Mucociliary clearance removes pathogens"
            }
        }

    @staticmethod
    def complement_cascade(pathogen: Pathogen) -> Dict:
        """
        Model complement cascade activation.

        ~30 proteins that work together to enhance inflammation and pathogen destruction.
        """
        return {
            "activation_pathway": "Classical, Alternative, or Lectin",
            "pathogen_surface_covered_percent": min(90, pathogen.virulence * 100),
            "mac_formation_rate": 0.8,  # Membrane Attack Complex
            "opsonization_enhancement": 3.0,  # Enhances phagocytosis 3x
            "c3a_c5a_release": True,  # Anaphylatoxins
            "inflammatory_cascade": True,
            "description": "Proteins mark pathogen for destruction and poke holes in cell membrane",
            "effectiveness": 0.85
        }

    @staticmethod
    def phagocytosis(pathogen: Pathogen) -> Dict:
        """
        Model phagocytic engulfment and destruction.

        Macrophages, dendritic cells, and neutrophils consume pathogens.
        """
        # Pathogens smaller than ~20 micrometers can be phagocytosed
        is_phagocytosable = pathogen.size_micrometers < 20

        if not is_phagocytosable:
            return {
                "success": False,
                "reason": "Pathogen too large for standard phagocytosis",
                "pathogen_eliminated": 0,
            }

        pathogen_killed = int(100 * (1 - pathogen.virulence))

        return {
            "success": True,
            "pathogen_type": pathogen.pathogen_type.value,
            "phagocytes_recruited": int(50 / (pathogen.virulence + 0.1)),
            "pathogens_eliminated_percent": pathogen_killed,
            "phagolysosome_formation": True,
            "reactive_oxygen_species_produced": True,
            "duration_minutes": 30,
            "effectiveness": 0.90,
            "description": "Phagocyte engulfs pathogen in phagolysosome and kills with ROS"
        }

    @staticmethod
    def interferon_response(pathogen: Pathogen) -> Dict:
        """
        Model interferon (antiviral) response.

        Type I interferons: IFN-alpha and IFN-beta
        """
        if pathogen.pathogen_type != PathogenType.VIRUS:
            return {
                "triggered": False,
                "reason": "Interferons specifically target viruses",
            }

        return {
            "triggered": True,
            "interferon_types": ["IFN-alpha", "IFN-beta"],
            "interferon_concentration": f"{100 * pathogen.virulence:.0f} IU/mL",
            "antiviral_state_induction": True,
            "affected_cells": "All cells in infected tissue",
            "protein_synthesis_inhibition": 0.85,
            "viral_replication_suppression": 0.90,
            "description": "Infected cells release interferons that prime neighbors",
            "effectiveness": 0.80
        }


class AdaptiveImmunity:
    """Models adaptive (specific) immune mechanisms"""

    def __init__(self):
        self.t_cells_total = 1_000_000_000  # ~1 billion T cells in circulation
        self.t_cell_repertoire = 100_000_000  # ~100 million different specificities
        self.b_cells_total = 100_000_000  # ~100 million B cells

    def t_cell_activation(self, antigen: Antigen) -> Dict:
        """
        Model T-cell activation cascade.

        Requires antigen presentation via MHC and costimulatory signals.
        """
        # Estimate T cells specific to antigen (~1 in 100,000)
        naive_t_cells = int(self.t_cells_total / 100_000)

        return {
            "antigen": antigen.name,
            "mhc_presentation": True,
            "naive_t_cells_activated": naive_t_cells,
            "activation_requirements": [
                "TCR-MHC binding (signal 1)",
                "Costimulatory signals (signal 2)",
                "Cytokine signals (signal 3)"
            ],
            "t_cell_proliferation_rate": 8,  # Divide every 6-8 hours
            "clonal_expansion_factor": 50,  # 50x increase over 5 days
            "effector_t_cells_generated": naive_t_cells * 50,
            "memory_t_cells_generated": int(naive_t_cells * 50 * 0.1),
            "differentiation": [
                "Th1 (IFN-gamma, cell killing)",
                "Th2 (IL-4, antibody help)",
                "Th17 (IL-17, inflammation)",
                "Treg (IL-10, tolerance)"
            ],
            "response_onset_days": 3,
            "peak_response_days": 10,
            "effectiveness": 0.95
        }

    def b_cell_activation(self, antigen: Antigen) -> Dict:
        """
        Model B-cell activation and germinal center reaction.

        Produces antibodies specific to antigen.
        """
        naive_b_cells = int(self.b_cells_total / 100_000)

        return {
            "antigen": antigen.name,
            "naive_b_cells_activated": naive_b_cells,
            "activation_requirements": [
                "T-cell help (CD4+)",
                "Antigen binding to BCR",
                "Costimulatory signals"
            ],
            "germinal_center_response": True,
            "somatic_hypermutation": True,
            "antibody_affinity_improvement_fold": 100,
            "plasma_cells_generated": int(naive_b_cells * 1000),
            "memory_b_cells_generated": int(naive_b_cells * 100),
            "antibodies_produced_per_plasma_cell_per_day": 2000,
            "total_antibodies_produced": int(naive_b_cells * 1000 * 2000),
            "response_onset_days": 5,
            "peak_antibody_titers_days": 14,
            "effectiveness": 0.95
        }

    def antibody_production_kinetics(
        self, antigen: Antigen, days_post_infection: int
    ) -> Dict:
        """
        Model antibody production over time post-infection.

        Primary vs. secondary response kinetics.
        """
        # Simplified kinetic model
        if days_post_infection < 5:
            antibody_titer = 0
            response_type = "Lag phase"
        elif days_post_infection < 14:
            # Linear increase
            antibody_titer = 1000 * (days_post_infection - 5)
            response_type = "Primary response - IgM dominant"
        elif days_post_infection < 21:
            # Peak and plateau
            antibody_titer = 9000 + 1000 * (21 - days_post_infection)
            response_type = "Primary response - IgG emergence"
        else:
            # Slow decline
            antibody_titer = max(5000, 10000 - 100 * days_post_infection)
            response_type = "Decline phase"

        return {
            "antigen": antigen.name,
            "days_post_infection": days_post_infection,
            "antibody_titer": antibody_titer,
            "antibody_titer_unit": "arbitrary units",
            "response_phase": response_type,
            "primary_response_timeline": {
                "lag_phase_days": 5,
                "exponential_phase_days": "5-14",
                "plateau_phase_days": "14-21",
                "decline_phase_days": "21+"
            },
            "isotype_composition": {
                "IgM": 0.5 if days_post_infection < 14 else 0.1,
                "IgG": 0.1 if days_post_infection < 14 else 0.8,
                "IgA": 0.05,
                "IgE": 0.02,
                "IgD": 0.02,
            },
            "effectiveness": antibody_titer / 10000  # Normalized
        }


class ImmuneMemory:
    """Models immune memory and long-term protection"""

    @staticmethod
    def memory_cell_characteristics() -> Dict:
        """Describe characteristics of immune memory cells"""
        return {
            "memory_t_cells": {
                "lifespan_years": 10,
                "activation_threshold": "Lower than naive T cells",
                "response_speed": "Faster (24-48 hours vs 5-7 days)",
                "effector_function": "Immediate IL-2 and IFN-gamma production",
                "proliferation_rate": "Faster clonal expansion",
                "maintenance": "Long-lived in lymph nodes and tissues"
            },
            "memory_b_cells": {
                "lifespan_years": 10,
                "activation_threshold": "Lower antigen required",
                "response_speed": "Faster antibody production",
                "antibody_affinity": "Higher (somatic hypermutation)",
                "response_magnitude": "10-100x higher than primary",
                "maintenance": "Persist in bone marrow niches"
            },
            "memory_generation": {
                "timing": "Develops during primary response (days 5-14)",
                "fraction_of_response": "~10% of activated cells become memory",
                "duration": "Can last decades",
                "booster_effect": "Vaccination maintains memory"
            }
        }

    @staticmethod
    def secondary_response_kinetics(
        antigen: Antigen, days_post_second_exposure: int
    ) -> Dict:
        """
        Model faster secondary immune response.

        Results from immune memory cells responding to re-encounter.
        """
        if days_post_second_exposure < 2:
            titer = 0
            phase = "Immediate activation phase"
        elif days_post_second_exposure < 7:
            # Much faster rise than primary
            titer = 10000 * days_post_second_exposure
            phase = "Rapid expansion"
        else:
            titer = min(100000, 70000 + 5000 * days_post_second_exposure)
            phase = "High plateau"

        return {
            "antigen": antigen.name,
            "days_post_reexposure": days_post_second_exposure,
            "antibody_titer": titer,
            "response_characteristics": {
                "lag_phase": "1-2 days (vs 5 days primary)",
                "peak_titer": "10-100x higher than primary",
                "isotype": "Predominantly IgG from start",
                "affinity": "Higher due to somatic hypermutation",
                "duration": "Longer maintenance"
            },
            "clinical_significance": "Booster vaccines take advantage of memory response",
            "effectiveness": 0.98
        }


class ImmuneRegulation:
    """Models immune tolerance and regulatory mechanisms"""

    @staticmethod
    def self_tolerance_mechanisms() -> Dict:
        """Mechanisms that prevent autoimmunity"""
        return {
            "central_tolerance": {
                "location": "Thymus (T cells), Bone marrow (B cells)",
                "mechanism": "Clonal deletion of self-reactive cells",
                "efficiency": 0.99,
                "escape_rate": 0.01,
                "description": "Eliminates ~99% of self-reactive cells during development"
            },
            "peripheral_tolerance": {
                "regulatory_t_cells": {
                    "percentage_of_total_t_cells": 0.05,
                    "mechanisms": ["IL-10 secretion", "TGF-beta secretion", "Cell contact"],
                    "targets": "Autoreactive effector T cells",
                    "effectiveness": 0.95
                },
                "immune_privilege": {
                    "locations": ["Brain", "Eye", "Testes"],
                    "mechanism": "Physical barriers + immunosuppressive factors",
                    "immune_rejection_rate": 0.05
                },
                "tolerance_induction": {
                    "mechanisms": ["Anergy", "Deletion", "Suppression"],
                    "antigen_dose": "Low dose tolerance common",
                    "effectiveness": 0.90
                }
            },
            "breakdown_consequences": "Autoimmune diseases when tolerance fails",
            "genetic_basis": "HLA genes strongly associated with autoimmunity"
        }

    @staticmethod
    def immune_checkpoints() -> Dict:
        """Mechanisms that regulate immune cell activation"""
        return {
            "activating_signals": {
                "TCR_activation": True,
                "CD28_costimulation": True,
                "cytokine_signals": True,
                "tlr_signaling": True
            },
            "inhibitory_signals": {
                "CTLA4": "Competes with CD28 for B7 ligands",
                "PD1": "Inhibits TCR and CD28 signaling",
                "LAG3": "Competes for MHC-II binding",
                "TIGIT": "Competes for CD155/CD112 binding",
                "role": "Prevent excessive immune activation"
            },
            "clinical_applications": {
                "checkpoint_blockade": "Anti-PD1, Anti-CTLA4 in cancer therapy",
                "improved_response": "Release brakes on anti-tumor immunity"
            },
            "balance": "Activation vs. inhibition determines immune outcome"
        }


class ImmuneSystem:
    """
    Complete immune system implementation based on Q16:78.

    Integrates:
    - Innate immunity (rapid, non-specific)
    - Adaptive immunity (slow, highly specific)
    - Immune memory (long-lasting protection)
    - Immune tolerance (self/non-self discrimination)
    """

    def __init__(self):
        """Initialize immune system module"""
        self.innate = InnateImmunity()
        self.adaptive = AdaptiveImmunity()
        self.memory = ImmuneMemory()
        self.regulation = ImmuneRegulation()
        logger.info("ImmuneSystem module initialized per Q16:78")

    def innate_immune_response(self, pathogen: Pathogen) -> Dict:
        """
        Comprehensive innate immune response to pathogen.

        Combines physical barriers, complement, and phagocytosis.

        Args:
            pathogen: Pathogen object

        Returns:
            Dict with response mechanisms and effectiveness
        """
        barriers = self.innate.physical_barriers()
        complement = self.innate.complement_cascade(pathogen)
        phagocytes = self.innate.phagocytosis(pathogen)
        interferons = self.innate.interferon_response(pathogen)

        # Calculate overall effectiveness
        barrier_effectiveness = 0.99  # Physical barriers
        complement_effectiveness = complement.get("effectiveness", 0)
        phagocyte_effectiveness = phagocytes.get("effectiveness", 0)
        interferon_effectiveness = interferons.get("effectiveness", 0)

        total_pathogen_reduction = (
            barrier_effectiveness +
            (1 - barrier_effectiveness) * complement_effectiveness +
            (1 - barrier_effectiveness) * phagocyte_effectiveness +
            (1 - barrier_effectiveness) * interferon_effectiveness
        ) / 4

        return {
            "pathogen": pathogen.name,
            "physical_barriers": barriers,
            "complement_cascade": complement,
            "phagocytosis": phagocytes,
            "interferon_response": interferons,
            "pathogen_reduction": min(0.95, total_pathogen_reduction),
            "response_onset": "Minutes to hours",
            "response_type": "Non-specific but effective first-line defense",
            "quranic_analogy": "Q16:78 - Sensory perception of threat (like immune sensors)"
        }

    def adaptive_immune_response(self, antigen: Antigen) -> Dict:
        """
        Comprehensive adaptive immune response to antigen.

        Combines T-cell and B-cell responses.

        Args:
            antigen: Antigen object

        Returns:
            Dict with T-cell and B-cell responses
        """
        t_cell_response = self.adaptive.t_cell_activation(antigen)
        b_cell_response = self.adaptive.b_cell_activation(antigen)

        return {
            "antigen": antigen.name,
            "t_cell_response": t_cell_response,
            "b_cell_response": b_cell_response,
            "coordinated_response": "T helper cells provide help to B cells",
            "response_onset": "3-5 days for initial response",
            "peak_response": "7-14 days",
            "duration": "Weeks to months (primary response)",
            "memory_formation": "Long-lasting immune memory develops",
            "specificity": f"Trillion different antigen specificities possible"
        }

    def antibody_production(self, antigen_type: str, days_post_infection: int = 7) -> Dict:
        """
        Calculate antibody production over infection timeline.

        Args:
            antigen_type: Type of antigen (bacterial, viral, etc.)
            days_post_infection: Days since infection/vaccination

        Returns:
            Dict with antibody titers and kinetics
        """
        # Create example antigen
        antigen = Antigen(
            name=f"{antigen_type} antigen",
            molecular_weight=50000,
            epitope_sequence="EXAMPLE_EPITOPE",
            immunogenicity=0.8,
            source_pathogen=antigen_type
        )

        return self.adaptive.antibody_production_kinetics(antigen, days_post_infection)

    def immune_memory(self, antigen: Antigen) -> Dict:
        """
        Get immune memory characteristics and recall response.

        Args:
            antigen: Antigen object

        Returns:
            Dict with memory cell info and secondary response
        """
        memory_chars = self.memory.memory_cell_characteristics()
        secondary_response = self.memory.secondary_response_kinetics(antigen, days_post_second_exposure=7)

        return {
            "antigen": antigen.name,
            "memory_characteristics": memory_chars,
            "secondary_response": secondary_response,
            "protective_immunity": "Memory ensures rapid response to re-exposure",
            "duration": "10+ years for many pathogens",
            "vaccination_principle": "Use memory response to provide protection without disease"
        }

    def immune_tolerance(self) -> Dict:
        """
        Get information about immune tolerance mechanisms.

        Protects against autoimmunity and excessive inflammation.

        Returns:
            Dict with tolerance mechanisms
        """
        self_tolerance = self.regulation.self_tolerance_mechanisms()
        checkpoints = self.regulation.immune_checkpoints()

        return {
            "self_tolerance_mechanisms": self_tolerance,
            "immune_checkpoints": checkpoints,
            "balance": "Immunity vs. Tolerance",
            "autoimmune_disease": "Occurs when tolerance mechanisms fail",
            "immunosuppression": "Excessive tolerance can allow pathogens",
            "therapeutic_targets": [
                "Enhance tolerance in autoimmunity",
                "Reduce tolerance in cancer (checkpoint inhibitors)",
            ]
        }

    def simulate_infection_response(
        self, pathogen: Pathogen, days: int = 21
    ) -> List[Dict]:
        """
        Simulate immune response over time during infection.

        Args:
            pathogen: Pathogen object
            days: Number of days to simulate

        Returns:
            List of daily response snapshots
        """
        timeline = []

        for day in range(1, days + 1):
            if day == 1:
                phase = "Infection"
                innate_response_level = 0.1  # Just starting
                adaptive_response_level = 0.0
            elif day <= 3:
                phase = "Early innate response"
                innate_response_level = min(0.9, 0.1 * day)
                adaptive_response_level = 0.0
            elif day <= 7:
                phase = "Adaptive response initiation"
                innate_response_level = 0.9
                adaptive_response_level = 0.1 * (day - 3)
            elif day <= 14:
                phase = "Peak adaptive response"
                innate_response_level = 0.8
                adaptive_response_level = min(0.95, 0.1 * (day - 3))
            else:
                phase = "Pathogen control and clearance"
                innate_response_level = 0.5
                adaptive_response_level = 0.9

            timeline.append({
                "day": day,
                "phase": phase,
                "innate_response_level": innate_response_level,
                "adaptive_response_level": adaptive_response_level,
                "combined_response": innate_response_level + (1 - innate_response_level) * adaptive_response_level,
            })

        return timeline


def main():
    """Example usage and demonstrations"""
    immune_system = ImmuneSystem()

    print("=" * 70)
    print("QURANIC IMMUNE SYSTEM (Q16:78 - Faculties of Perception)")
    print("=" * 70)

    # Create example pathogens
    bacteria = Pathogen(
        name="Streptococcus pneumoniae",
        pathogen_type=PathogenType.BACTERIA,
        virulence=0.6,
        size_micrometers=0.8,
        replication_rate=1.0,  # Doubles per hour
        immunogenicity=0.8
    )

    virus = Pathogen(
        name="Influenza virus",
        pathogen_type=PathogenType.VIRUS,
        virulence=0.7,
        size_micrometers=0.1,
        replication_rate=2.0,  # Replicates faster
        immunogenicity=0.9
    )

    # Example 1: Innate response to bacteria
    print("\n1. INNATE IMMUNE RESPONSE TO BACTERIA")
    print("-" * 70)
    innate_response = immune_system.innate_immune_response(bacteria)
    print(f"Pathogen: {innate_response['pathogen']}")
    print(f"Pathogen reduction: {innate_response['pathogen_reduction']:.0%}")
    print(f"Response onset: {innate_response['response_onset']}")

    # Example 2: Antibody production over time
    print("\n2. ANTIBODY PRODUCTION KINETICS (Primary Response)")
    print("-" * 70)
    for day in [1, 5, 10, 14, 21, 30]:
        ab_response = immune_system.antibody_production("bacterial", days_post_infection=day)
        print(f"Day {day:2d}: Titer = {ab_response['antibody_titer']:6.0f} | Phase: {ab_response['response_phase']}")

    # Example 3: Immune memory
    print("\n3. IMMUNE MEMORY AND SECONDARY RESPONSE")
    print("-" * 70)
    antigen = Antigen(
        name="Tetanus toxoid",
        molecular_weight=95000,
        epitope_sequence="EPITOPE",
        immunogenicity=0.95,
        source_pathogen="Clostridium tetani"
    )
    memory = immune_system.immune_memory(antigen)
    print(f"Memory T cells lifespan: {memory['memory_characteristics']['memory_t_cells']['lifespan_years']} years")
    print(f"Memory B cells lifespan: {memory['memory_characteristics']['memory_b_cells']['lifespan_years']} years")
    print(f"Secondary response fold increase: {memory['secondary_response']['response_characteristics']['peak_titer']/70000:.0f}x")

    # Example 4: Infection timeline
    print("\n4. INFECTION TIMELINE - COORDINATED IMMUNE RESPONSE")
    print("-" * 70)
    timeline = immune_system.simulate_infection_response(bacteria, days=21)
    for snapshot in timeline[::3]:  # Every 3 days
        print(f"Day {snapshot['day']:2d}: {snapshot['phase']:40s} | "
              f"Innate: {snapshot['innate_response_level']:.0%} | "
              f"Adaptive: {snapshot['adaptive_response_level']:.0%}")


if __name__ == "__main__":
    main()
