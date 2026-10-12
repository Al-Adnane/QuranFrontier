"""
Quranic Genetics and Inheritance Module
Quranic Reference: Q76:2 (Creation from Mixed Drops)
"We have created Man from a drop of mixed sperm (nutfah min amshaj)"
This verse emphasizes the genetic contribution from both parents.

Scientific accuracy: Based on Mendelian genetics and modern molecular biology
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional, Set
from collections import Counter
import logging
import random


logger = logging.getLogger(__name__)


@dataclass
class Allele:
    """Represents an allele (variant) of a gene"""
    name: str
    dominant: bool
    frequency: float  # Population frequency


@dataclass
class Gene:
    """Represents a gene with multiple alleles"""
    name: str
    chromosome: str
    position: int
    alleles: List[Allele]


@dataclass
class Genotype:
    """Represents an organism's genetic makeup"""
    gene_id: str
    allele_1: str
    allele_2: str

    def is_homozygous(self) -> bool:
        """Check if homozygous (both alleles identical)"""
        return self.allele_1 == self.allele_2

    def is_heterozygous(self) -> bool:
        """Check if heterozygous (alleles different)"""
        return self.allele_1 != self.allele_2


@dataclass
class Phenotype:
    """Represents observable traits from genotype"""
    trait_name: str
    expression: str
    genotype_basis: Genotype
    environmental_factors: Dict[str, float]


class PunnettSquare:
    """Implements Punnett square for genetic crosses"""

    def __init__(self, parent1_genotype: Genotype, parent2_genotype: Genotype):
        """
        Initialize Punnett square for two parents.

        Args:
            parent1_genotype: Mother's genotype
            parent2_genotype: Father's genotype
        """
        self.parent1 = parent1_genotype
        self.parent2 = parent2_genotype
        self.offspring_genotypes = self._calculate_offspring()

    def _calculate_offspring(self) -> List[Genotype]:
        """
        Calculate all possible offspring genotypes.

        Returns:
            List of possible offspring genotypes
        """
        parent1_alleles = [self.parent1.allele_1, self.parent1.allele_2]
        parent2_alleles = [self.parent2.allele_1, self.parent2.allele_2]

        offspring = []
        for allele1 in parent1_alleles:
            for allele2 in parent2_alleles:
                # Randomly assign which allele comes from which parent
                if random.choice([True, False]):
                    offspring.append(Genotype(
                        gene_id=self.parent1.gene_id,
                        allele_1=allele1,
                        allele_2=allele2
                    ))
                else:
                    offspring.append(Genotype(
                        gene_id=self.parent1.gene_id,
                        allele_1=allele2,
                        allele_2=allele1
                    ))
        return offspring

    def get_offspring_ratios(self) -> Dict[str, float]:
        """
        Get genotypic and phenotypic ratios of offspring.

        Returns:
            Dict with genotype counts and ratios
        """
        genotype_counts = Counter()
        for offspring in self.offspring_genotypes:
            # Normalize genotype representation (e.g., Aa and aA are same)
            normalized = "".join(sorted([offspring.allele_1, offspring.allele_2]))
            genotype_counts[normalized] += 1

        ratios = {}
        total = len(self.offspring_genotypes)
        for genotype, count in genotype_counts.items():
            ratios[genotype] = count / total

        return ratios


class ChromosomeAssortment:
    """Manages independent assortment and recombination"""

    def __init__(self, num_chromosomes: int = 23):
        """
        Initialize chromosome assortment.

        Args:
            num_chromosomes: Human diploid number = 46 (23 pairs)
        """
        self.haploid_chromosomes = num_chromosomes
        self.diploid_chromosomes = num_chromosomes * 2

    def random_assortment(self, num_offspring: int = 1000) -> List[List[int]]:
        """
        Simulate random assortment of chromosomes during meiosis.

        Args:
            num_offspring: Number of gametes to generate

        Returns:
            List of chromosome combinations
        """
        assortments = []
        for _ in range(num_offspring):
            # Each gamete receives one chromosome from each homologous pair
            gamete = []
            for chromosome_pair in range(self.haploid_chromosomes):
                # Random selection: 0 or 1 (from which parent chromosome)
                gamete.append(random.randint(0, 1))
            assortments.append(gamete)

        return assortments

    def calculate_diversity(self, num_offspring: int = 1000) -> float:
        """
        Calculate genetic diversity from independent assortment.

        Diversity = 2^n where n = number of chromosome pairs

        Args:
            num_offspring: Sample size for calculation

        Returns:
            Diversity score (0.0 to 1.0, where 1.0 is maximum theoretical diversity)
        """
        theoretical_max = 2 ** self.haploid_chromosomes
        assortments = self.random_assortment(num_offspring)
        unique_assortments = len(set(tuple(a) for a in assortments))

        diversity = unique_assortments / min(num_offspring, theoretical_max)
        return min(diversity, 1.0)


class HardyWeinbergEquilibrium:
    """Implements Hardy-Weinberg equilibrium calculations"""

    def __init__(self, allele_freq_p: float, allele_freq_q: float):
        """
        Initialize with allele frequencies.

        Args:
            allele_freq_p: Frequency of dominant allele (A)
            allele_freq_q: Frequency of recessive allele (a)
        """
        self.p = allele_freq_p
        self.q = allele_freq_q

        if abs((self.p + self.q) - 1.0) > 0.001:
            raise ValueError("Allele frequencies must sum to 1.0")

    def genotype_frequencies(self) -> Dict[str, float]:
        """
        Calculate genotype frequencies at Hardy-Weinberg equilibrium.

        Equation: p² + 2pq + q² = 1

        Returns:
            Dict with frequencies of AA, Aa, aa
        """
        return {
            "AA": self.p ** 2,
            "Aa": 2 * self.p * self.q,
            "aa": self.q ** 2,
        }

    def allele_frequencies_from_genotypes(
        self, genotype_counts: Dict[str, int]
    ) -> Tuple[float, float]:
        """
        Calculate allele frequencies from observed genotype counts.

        Args:
            genotype_counts: Dict with counts of AA, Aa, aa

        Returns:
            Tuple of (p, q) frequencies
        """
        total = sum(genotype_counts.values())

        # Each AA contributes 2 A alleles, each Aa contributes 1 A allele
        a_alleles = (
            2 * genotype_counts.get("AA", 0) +
            genotype_counts.get("Aa", 0)
        )

        a_frequency = a_alleles / (2 * total)
        a_frequency = min(max(a_frequency, 0.0), 1.0)  # Clamp to [0, 1]

        return (a_frequency, 1.0 - a_frequency)


class GeneticsInheritance:
    """
    Complete genetics and inheritance implementation based on Q76:2.

    Implements:
    - Mendelian inheritance patterns
    - Chromosome assortment
    - Hardy-Weinberg equilibrium
    - Phenotypic expression
    - Gender determination
    """

    def __init__(self):
        """Initialize genetics inheritance module"""
        self.genes_database = self._initialize_genes_database()
        self.populations = {}
        logger.info("GeneticsInheritance module initialized per Q76:2")

    def _initialize_genes_database(self) -> Dict[str, Gene]:
        """Initialize database of common human genes"""
        return {
            "ABO": Gene(
                name="ABO Blood Group",
                chromosome="9",
                position=133_000_000,
                alleles=[
                    Allele("A", dominant=True, frequency=0.35),
                    Allele("B", dominant=True, frequency=0.10),
                    Allele("O", dominant=False, frequency=0.55),
                ]
            ),
            "Rh": Gene(
                name="Rh Factor",
                chromosome="1",
                position=25_300_000,
                alleles=[
                    Allele("D", dominant=True, frequency=0.85),
                    Allele("d", dominant=False, frequency=0.15),
                ]
            ),
            "Eye": Gene(
                name="Eye Color (simplified)",
                chromosome="15",
                position=28_000_000,
                alleles=[
                    Allele("Brown", dominant=True, frequency=0.79),
                    Allele("Blue", dominant=False, frequency=0.21),
                ]
            ),
        }

    def mendelian_inheritance(
        self, parent1_genotype: Genotype, parent2_genotype: Genotype
    ) -> Dict:
        """
        Calculate Mendelian inheritance using Punnett square.

        Args:
            parent1_genotype: Mother's genotype
            parent2_genotype: Father's genotype

        Returns:
            Dict with offspring genotypes and phenotypic ratios
        """
        punnett = PunnettSquare(parent1_genotype, parent2_genotype)

        return {
            "parent1_genotype": f"{parent1_genotype.allele_1}{parent1_genotype.allele_2}",
            "parent2_genotype": f"{parent2_genotype.allele_1}{parent2_genotype.allele_2}",
            "offspring_genotype_ratios": punnett.get_offspring_ratios(),
            "possible_offspring_genotypes": [
                f"{o.allele_1}{o.allele_2}" for o in punnett.offspring_genotypes
            ],
            "genetic_contribution": "Each parent contributes one allele (Q76:2)",
        }

    def dna_recombination(
        self, num_offspring: int = 1000
    ) -> Dict:
        """
        Simulate DNA recombination and independent assortment.

        Reflects the random shuffling of chromosomes during meiosis.

        Args:
            num_offspring: Number of offspring to simulate

        Returns:
            Dict with recombination statistics
        """
        assortment = ChromosomeAssortment(num_chromosomes=23)
        assortments = assortment.random_assortment(num_offspring)

        # Calculate diversity
        unique_combinations = len(set(tuple(a) for a in assortments))
        theoretical_combinations = 2 ** 23  # ~8.4 million

        return {
            "num_offspring_simulated": num_offspring,
            "unique_chromosome_combinations": unique_combinations,
            "theoretical_maximum_combinations": theoretical_combinations,
            "diversity_achieved": unique_combinations / num_offspring,
            "diversity_ratio": f"1 in {theoretical_combinations // unique_combinations}",
            "note": "Each human has ~8.4 million possible chromosome combinations",
            "explanation": "Why siblings are genetically unique despite shared parents (Q76:2)",
        }

    def phenotypic_expression(
        self, genotype: Genotype, environment_factors: Dict[str, float] = None
    ) -> Phenotype:
        """
        Calculate phenotypic expression from genotype and environment.

        Phenotype = Genotype + Environment (simplified model)

        Args:
            genotype: Individual's genotype
            environment_factors: Environmental modifiers (0.0 to 1.0)

        Returns:
            Phenotype object with observable trait
        """
        if environment_factors is None:
            environment_factors = {}

        # Simplified phenotype determination
        if genotype.is_homozygous():
            if genotype.allele_1 == genotype.allele_1:
                expression = "Homozygous dominant" if genotype.allele_1.isupper() else "Homozygous recessive"
            else:
                expression = "Homozygous"
        else:
            expression = "Heterozygous"

        # Environmental factors modify expression
        environmental_modifier = sum(environment_factors.values()) / max(len(environment_factors), 1)

        phenotype = Phenotype(
            trait_name=genotype.gene_id,
            expression=expression,
            genotype_basis=genotype,
            environmental_factors=environment_factors
        )

        return phenotype

    def genetic_diversity_calculation(
        self, parent1_genotypes: List[Genotype], parent2_genotypes: List[Genotype]
    ) -> Dict:
        """
        Calculate genetic diversity from parental contribution.

        Uses heterozygosity and allelic diversity metrics.

        Args:
            parent1_genotypes: Mother's genotypes for multiple loci
            parent2_genotypes: Father's genotypes for multiple loci

        Returns:
            Dict with diversity metrics
        """
        all_offspring = []
        for p1_gen, p2_gen in zip(parent1_genotypes, parent2_genotypes):
            punnett = PunnettSquare(p1_gen, p2_gen)
            all_offspring.extend(punnett.offspring_genotypes)

        # Calculate heterozygosity
        heterozygous_count = sum(1 for g in all_offspring if g.is_heterozygous())
        expected_heterozygosity = heterozygous_count / len(all_offspring)

        # Calculate allelic diversity
        allele_set = set()
        for genotype in all_offspring:
            allele_set.add(genotype.allele_1)
            allele_set.add(genotype.allele_2)

        allelic_diversity = len(allele_set)

        return {
            "num_loci": len(parent1_genotypes),
            "offspring_generated": len(all_offspring),
            "heterozygosity": expected_heterozygosity,
            "allelic_diversity": allelic_diversity,
            "diversity_score": expected_heterozygosity * (allelic_diversity / 10),  # Normalized
            "interpretation": "Higher diversity means more genetic uniqueness",
            "quranic_basis": "Q76:2 - Creation from mixed drops (male + female genetic material)",
        }

    def gender_determination(self, num_offspring: int = 1000) -> Dict:
        """
        Simulate XY gender determination system.

        Male: XY (from father's Y chromosome)
        Female: XX (two X chromosomes)

        Args:
            num_offspring: Number of offspring to simulate

        Returns:
            Dict with sex ratio and genetics
        """
        male_count = 0
        female_count = 0

        for _ in range(num_offspring):
            # Father always contributes X or Y (50/50)
            # Mother always contributes X
            father_sex_chromosome = random.choice(["X", "Y"])
            child_sex = f"X{father_sex_chromosome}"

            if child_sex == "XY":
                male_count += 1
            else:  # XX
                female_count += 1

        return {
            "num_offspring": num_offspring,
            "males_XY": male_count,
            "females_XX": female_count,
            "male_ratio": male_count / num_offspring,
            "female_ratio": female_count / num_offspring,
            "expected_ratio": "1:1 (50% male, 50% female)",
            "genetic_basis": "Father's XY chromosome determines offspring sex",
            "note": "Slight population deviation (51% male, 49% female) due to Y-linked factors",
        }

    def hardy_weinberg_analysis(
        self, allele_p_freq: float, allele_q_freq: float, population_size: int = 10000
    ) -> Dict:
        """
        Analyze population genetics using Hardy-Weinberg equilibrium.

        Args:
            allele_p_freq: Frequency of allele P in population
            allele_q_freq: Frequency of allele q in population
            population_size: Population size for analysis

        Returns:
            Dict with equilibrium analysis
        """
        hw = HardyWeinbergEquilibrium(allele_p_freq, allele_q_freq)
        genotype_freqs = hw.genotype_frequencies()

        # Project to population
        expected_counts = {
            genotype: int(freq * population_size)
            for genotype, freq in genotype_freqs.items()
        }

        return {
            "allele_p_frequency": allele_p_freq,
            "allele_q_frequency": allele_q_freq,
            "genotype_frequencies": genotype_freqs,
            "expected_population_counts": expected_counts,
            "population_size": population_size,
            "equation": "p² + 2pq + q² = 1",
            "genetic_diversity": sum(genotype_freqs.values()),
            "conditions_required": [
                "No mutations",
                "No selection pressure",
                "Random mating",
                "No migration",
                "Large population size"
            ]
        }

    def recessive_disease_carrier_frequency(self, allele_q_freq: float) -> Dict:
        """
        Calculate carrier frequency for recessive genetic diseases.

        Example: Cystic Fibrosis (q = 0.02 in European population)

        Args:
            allele_q_freq: Frequency of recessive disease allele

        Returns:
            Dict with carrier and disease frequencies
        """
        p = 1 - allele_q_freq
        q = allele_q_freq

        return {
            "recessive_allele_frequency": q,
            "homozygous_recessive_frequency": q ** 2,
            "heterozygous_carrier_frequency": 2 * p * q,
            "homozygous_dominant_frequency": p ** 2,
            "disease_incidence": f"1 in {int(1 / (q ** 2))} individuals",
            "carrier_incidence": f"1 in {int(1 / (2 * p * q))} individuals",
            "genetics": "Carriers are heterozygous (Aa) but phenotypically normal",
        }

    def simulate_genetic_cross_pedigree(
        self, generations: int = 3, trait_gene: str = "Eye"
    ) -> Dict:
        """
        Simulate multi-generation pedigree for trait inheritance.

        Args:
            generations: Number of generations to simulate
            trait_gene: Gene to track (from genes_database)

        Returns:
            Dict with pedigree structure and trait inheritance
        """
        if trait_gene not in self.genes_database:
            raise ValueError(f"Gene {trait_gene} not in database")

        gene = self.genes_database[trait_gene]

        pedigree = {
            "generations": generations,
            "trait_tracked": trait_gene,
            "family_structure": [],
        }

        # Generation 0 (grandparents)
        gen0_individuals = [
            {
                "id": "I-1",
                "genotype": f"{random.choice([a.name for a in gene.alleles])}"
                           f"{random.choice([a.name for a in gene.alleles])}",
                "generation": 0,
            },
            {
                "id": "I-2",
                "genotype": f"{random.choice([a.name for a in gene.alleles])}"
                           f"{random.choice([a.name for a in gene.alleles])}",
                "generation": 0,
            }
        ]
        pedigree["family_structure"].append(gen0_individuals)

        return pedigree


def main():
    """Example usage and demonstrations"""
    genetics = GeneticsInheritance()

    print("=" * 70)
    print("QURANIC GENETICS AND INHERITANCE (Q76:2)")
    print("Creation from mixed drops - Male and Female contributions")
    print("=" * 70)

    # Example 1: Mendelian inheritance (ABO blood group)
    print("\n1. MENDELIAN INHERITANCE - ABO Blood Group")
    print("-" * 70)
    parent1 = Genotype(gene_id="ABO", allele_1="A", allele_2="O")
    parent2 = Genotype(gene_id="ABO", allele_1="B", allele_2="O")
    inheritance = genetics.mendelian_inheritance(parent1, parent2)
    print(f"Parent 1 (Mother): {inheritance['parent1_genotype']}")
    print(f"Parent 2 (Father): {inheritance['parent2_genotype']}")
    print("Offspring genotype ratios:")
    for genotype, ratio in inheritance['offspring_genotype_ratios'].items():
        print(f"  {genotype}: {ratio:.0%}")

    # Example 2: DNA recombination
    print("\n2. DNA RECOMBINATION AND CHROMOSOME ASSORTMENT")
    print("-" * 70)
    recombination = genetics.dna_recombination(num_offspring=1000)
    print(f"Unique combinations found: {recombination['unique_chromosome_combinations']}")
    print(f"Theoretical maximum: {recombination['theoretical_maximum_combinations']:,}")
    print(f"Diversity achieved: {recombination['diversity_achieved']:.2%}")

    # Example 3: Gender determination
    print("\n3. GENDER DETERMINATION (XY System)")
    print("-" * 70)
    gender = genetics.gender_determination(num_offspring=1000)
    print(f"Males (XY): {gender['males_XY']} ({gender['male_ratio']:.1%})")
    print(f"Females (XX): {gender['females_XX']} ({gender['female_ratio']:.1%})")

    # Example 4: Hardy-Weinberg equilibrium
    print("\n4. HARDY-WEINBERG EQUILIBRIUM")
    print("-" * 70)
    hw = genetics.hardy_weinberg_analysis(
        allele_p_freq=0.70,
        allele_q_freq=0.30,
        population_size=10000
    )
    print(f"Allele P frequency: {hw['allele_p_frequency']:.0%}")
    print(f"Allele q frequency: {hw['allele_q_frequency']:.0%}")
    print("Expected genotype frequencies:")
    for genotype, freq in hw['genotype_frequencies'].items():
        print(f"  {genotype}: {freq:.1%}")

    # Example 5: Genetic diversity
    print("\n5. GENETIC DIVERSITY FROM MIXED PARENTAL CONTRIBUTION")
    print("-" * 70)
    parent_genotypes_1 = [
        Genotype("Gene1", "A", "a"),
        Genotype("Gene2", "B", "b"),
        Genotype("Gene3", "C", "c"),
    ]
    parent_genotypes_2 = [
        Genotype("Gene1", "A", "a"),
        Genotype("Gene2", "B", "b"),
        Genotype("Gene3", "C", "c"),
    ]
    diversity = genetics.genetic_diversity_calculation(
        parent_genotypes_1, parent_genotypes_2
    )
    print(f"Expected heterozygosity: {diversity['heterozygosity']:.1%}")
    print(f"Allelic diversity: {diversity['allelic_diversity']} alleles")
    print(f"Diversity score: {diversity['diversity_score']:.2f}")


if __name__ == "__main__":
    main()
