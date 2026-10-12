"""
Agriculture Biodiversity Module - Quranic Principles
===================================================
Implements crop diversity benefits from Quranic references.

Quranic References:
- Q16:8: "And (He has created) horses, mules, and donkeys, for you to ride
  and for adornment. And He creates other things of which you have no knowledge"
- Q6:99: "It is He who sends down water from the sky... produce gardens of
  date-palms and vines... and every kind of fruit"
- Q3:103: "Hold firmly to the rope of Allah all together and do not become divided"
- Q30:22: "And of His signs is the creation of the heavens and the earth,
  and the diversity of your languages and your colors"

This module covers genetic diversity, intercropping, polyculture, and ecosystem
resilience benefits.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
import math


@dataclass
class CropVariety:
    """Crop variety specification"""
    name: str
    disease_resistance: Dict[str, float]  # Disease: susceptibility (0-1)
    yield_potential: float  # kg/ha
    water_requirement: float  # mm/season
    soil_preference: str


class AgriculturalBiodiversity:
    """
    Crop diversity based on Quranic principles of variation and balance.

    References:
    - Q16:8: Variation in creation
    - Q6:99: Multiple types of crops and fruits
    - Q30:22: Diversity as a sign
    - Q3:103: Unity through diversity
    """

    # Common crop varieties (Quranic crops)
    CROP_VARIETIES = {
        "wheat": {
            "bread_wheat": {"disease_resistance": {"rust": 0.3, "mildew": 0.4, "septoria": 0.5},
                          "yield_potential": 7000, "water_requirement": 400, "soil_preference": "loam"},
            "durum_wheat": {"disease_resistance": {"rust": 0.4, "mildew": 0.5, "septoria": 0.6},
                          "yield_potential": 5000, "water_requirement": 350, "soil_preference": "clay"},
            "winter_wheat": {"disease_resistance": {"rust": 0.2, "mildew": 0.3, "septoria": 0.4},
                           "yield_potential": 8000, "water_requirement": 450, "soil_preference": "loam"}
        },
        "rice": {
            "indica": {"disease_resistance": {"blast": 0.4, "blight": 0.5, "brown_spot": 0.6},
                      "yield_potential": 8000, "water_requirement": 1200, "soil_preference": "clay"},
            "japonica": {"disease_resistance": {"blast": 0.3, "blight": 0.4, "brown_spot": 0.5},
                        "yield_potential": 9000, "water_requirement": 1200, "soil_preference": "loam"},
            "aromatic": {"disease_resistance": {"blast": 0.5, "blight": 0.6, "brown_spot": 0.7},
                        "yield_potential": 6000, "water_requirement": 1200, "soil_preference": "loam"}
        },
        "date_palm": {
            "medjool": {"disease_resistance": {"bayoud": 0.6, "fusarium": 0.5, "root_rot": 0.4},
                       "yield_potential": 80000, "water_requirement": 1200, "soil_preference": "sandy"},
            "deglet_noor": {"disease_resistance": {"bayoud": 0.3, "fusarium": 0.6, "root_rot": 0.5},
                          "yield_potential": 100000, "water_requirement": 1200, "soil_preference": "clay"},
            "zahidi": {"disease_resistance": {"bayoud": 0.7, "fusarium": 0.4, "root_rot": 0.3},
                      "yield_potential": 70000, "water_requirement": 1000, "soil_preference": "sandy"}
        }
    }

    # Intercropping combinations
    INTERCROPPING_SYSTEMS = {
        "wheat_chickpea": {
            "description": "Legume-cereal system",
            "nitrogen_benefit_percent": 20,
            "yield_stability_improvement": 0.15,
            "pest_diversity_factor": 0.7,
            "water_efficiency_improvement": 0.10
        },
        "corn_beans": {
            "description": "Three sisters system (corn, beans, squash in Americas)",
            "nitrogen_benefit_percent": 30,
            "yield_stability_improvement": 0.20,
            "pest_diversity_factor": 0.8,
            "water_efficiency_improvement": 0.15
        },
        "date_palm_vegetables": {
            "description": "Shade farming under palms",
            "nitrogen_benefit_percent": 0,
            "yield_stability_improvement": 0.25,
            "pest_diversity_factor": 0.9,
            "water_efficiency_improvement": 0.20
        },
        "alley_cropping": {
            "description": "Crops between tree rows",
            "nitrogen_benefit_percent": 15,
            "yield_stability_improvement": 0.18,
            "pest_diversity_factor": 0.85,
            "water_efficiency_improvement": 0.12
        }
    }

    def __init__(self):
        """Initialize biodiversity framework"""
        self.diversity_data = {}

    def crop_variety_benefits(self, crop_name: str, variety_list: List[str],
                            diversity_proportion: Dict[str, float] = None) -> Dict:
        """
        Assess benefits of crop variety diversity.

        Diversity Index = Σ(p_i × ln(p_i)) where p_i = proportion of variety i

        Args:
            crop_name: Crop name
            variety_list: List of varieties to cultivate
            diversity_proportion: Proportions of each variety (if None, equal distribution)

        Returns:
            Diversity benefit analysis

        Reference: Q6:99 - "Every kind of fruit"
        """
        if crop_name not in self.CROP_VARIETIES:
            raise ValueError(f"Crop '{crop_name}' not found")

        crop_varieties = self.CROP_VARIETIES[crop_name]

        # Validate varieties
        for variety in variety_list:
            if variety not in crop_varieties:
                raise ValueError(f"Variety '{variety}' not found for {crop_name}")

        # Default equal proportions
        if diversity_proportion is None:
            prop = 1.0 / len(variety_list)
            diversity_proportion = {v: prop for v in variety_list}

        # Calculate Shannon diversity index
        shannon_index = 0
        for variety, proportion in diversity_proportion.items():
            if proportion > 0:
                shannon_index -= proportion * math.log(proportion)

        # Max diversity (all varieties equally represented)
        max_shannon = math.log(len(variety_list))

        # Normalize to 0-100 scale
        diversity_score = (shannon_index / max_shannon * 100) if max_shannon > 0 else 0

        # Disease resistance benefit (synergistic effect)
        combined_resistance = {}
        for disease in ["rust", "mildew", "blast", "blight", "bayoud", "fusarium", "root_rot"]:
            resistances = []
            for variety in variety_list:
                var_data = crop_varieties.get(variety, {})
                resistance = var_data.get("disease_resistance", {}).get(disease, 0.5)
                resistances.append(resistance * diversity_proportion.get(variety, 0))

            if resistances:
                # Combined resistance = product (more varieties = stronger protection)
                combined_val = max(resistances) * (1 - math.prod([1 - r for r in resistances]))
                combined_resistance[disease] = combined_val

        # Yield stability (diversity reduces single-variety failure risk)
        yield_stability_improvement = min(0.25, len(variety_list) * 0.10)  # Max 25% improvement

        # Pest pressure effect
        pest_vulnerability = 1.0 - (diversity_score / 100) * 0.5  # Diverse systems have ~50% less pest pressure

        return {
            "crop": crop_name,
            "number_of_varieties": len(variety_list),
            "variety_list": variety_list,
            "diversity_proportions": diversity_proportion,
            "shannon_diversity_index": round(shannon_index, 2),
            "maximum_diversity_index": round(max_shannon, 2),
            "diversity_score_percent": round(diversity_score, 1),
            "diversity_level": "High" if diversity_score >= 70 else "Moderate" if diversity_score >= 40 else "Low",
            "disease_resistance_improvement_percent": round((1 - max(combined_resistance.values())) * 100, 1) if combined_resistance else 0,
            "yield_stability_improvement_percent": round(yield_stability_improvement * 100, 1),
            "pest_vulnerability_factor": round(pest_vulnerability, 2),
            "combined_resistance_profile": combined_resistance,
            "resilience_benefit": "High" if diversity_score >= 70 else "Moderate" if diversity_score >= 40 else "Limited"
        }

    def genetic_diversity_measurement(self, allele_frequencies: Dict[str, float]) -> Dict:
        """
        Measure genetic diversity using allele frequencies.

        Heterozygosity (H) = 1 - Σ(p_i²) where p_i = allele frequency

        Args:
            allele_frequencies: Dict of allele names and their frequencies

        Returns:
            Genetic diversity metrics

        Reference: Q30:22 - Diversity in creation
        """
        # Verify frequencies sum to 1
        total_freq = sum(allele_frequencies.values())
        if abs(total_freq - 1.0) > 0.01:
            raise ValueError(f"Frequencies must sum to 1.0 (got {total_freq})")

        # Calculate heterozygosity (expected)
        heterozygosity = 1.0 - sum(f**2 for f in allele_frequencies.values())

        # Number of alleles
        num_alleles = len(allele_frequencies)

        # Polymorphic information content (PIC)
        pic = heterozygosity * (1 - 2 * heterozygosity)

        # Shannon diversity (alternative measure)
        shannon = -sum(f * math.log(f) if f > 0 else 0 for f in allele_frequencies.values())

        # Genetic diversity classification
        if heterozygosity > 0.35:
            diversity_status = "High genetic diversity - resilient"
        elif heterozygosity > 0.20:
            diversity_status = "Moderate diversity - acceptable"
        else:
            diversity_status = "Low diversity - genetic bottleneck risk"

        return {
            "allele_frequencies": allele_frequencies,
            "number_of_alleles": num_alleles,
            "expected_heterozygosity": round(heterozygosity, 3),
            "polymorphic_information_content": round(pic, 3),
            "shannon_diversity": round(shannon, 3),
            "genetic_diversity_status": diversity_status,
            "disease_resistance_capacity": "High" if heterozygosity > 0.35 else "Moderate" if heterozygosity > 0.20 else "Low",
            "recommendation": "Maintain diversity" if heterozygosity > 0.25 else "Increase genetic diversity through breeding programs"
        }

    def intercropping_benefits(self, crop1: str, crop2: str) -> Dict:
        """
        Calculate intercropping system benefits.

        Args:
            crop1: First crop name
            crop2: Second crop name (usually legume for nitrogen fixation)

        Returns:
            Intercropping benefit analysis

        Reference: Q3:103 - "Hold firmly together" (mixed cultivation)
        """
        # Define intercropping systems
        system_key = f"{crop1}_{crop2}".lower()
        if system_key not in self.INTERCROPPING_SYSTEMS:
            # Create generic system if not predefined
            system = {
                "description": f"{crop1} with {crop2}",
                "nitrogen_benefit_percent": 15 if "legume" in crop2.lower() or crop2 == "beans" else 0,
                "yield_stability_improvement": 0.15,
                "pest_diversity_factor": 0.75,
                "water_efficiency_improvement": 0.10
            }
        else:
            system = self.INTERCROPPING_SYSTEMS[system_key]

        # Yield calculation (land equivalent ratio)
        yield_crop1_monoculture = 5000  # kg/ha (baseline)
        yield_crop2_monoculture = 3000
        yield_crop1_intercrop = yield_crop1_monoculture * 0.7  # Usually 70% of monoculture
        yield_crop2_intercrop = yield_crop2_monoculture * 0.8

        # Land equivalent ratio (LER = Y1_inter/Y1_mono + Y2_inter/Y2_mono)
        ler = (yield_crop1_intercrop / yield_crop1_monoculture +
               yield_crop2_intercrop / yield_crop2_monoculture)

        # Benefits
        nitrogen_benefit = system["nitrogen_benefit_percent"]
        stability_improvement = system["yield_stability_improvement"] * 100
        pest_factor = system["pest_diversity_factor"]
        water_improvement = system["water_efficiency_improvement"] * 100

        # Overall productivity
        total_intercrop_yield = yield_crop1_intercrop + yield_crop2_intercrop
        total_monoculture_yield = yield_crop1_monoculture + yield_crop2_monoculture
        productivity_comparison = (total_intercrop_yield / total_monoculture_yield) * 100

        return {
            "crop1": crop1,
            "crop2": crop2,
            "system_description": system["description"],
            "crop1_monoculture_yield_kg_ha": yield_crop1_monoculture,
            "crop1_intercrop_yield_kg_ha": round(yield_crop1_intercrop, 0),
            "crop2_monoculture_yield_kg_ha": yield_crop2_monoculture,
            "crop2_intercrop_yield_kg_ha": round(yield_crop2_intercrop, 0),
            "land_equivalent_ratio": round(ler, 2),
            "total_intercrop_yield_kg_ha": round(total_intercrop_yield, 0),
            "total_monoculture_yield_kg_ha": round(total_monoculture_yield, 0),
            "productivity_percent_of_monoculture": round(productivity_comparison, 1),
            "nitrogen_fixation_benefit_percent": nitrogen_benefit,
            "yield_stability_improvement_percent": round(stability_improvement, 1),
            "pest_diversity_factor": pest_factor,
            "water_efficiency_improvement_percent": round(water_improvement, 1),
            "intercropping_recommendation": "Highly beneficial" if ler > 1.25 else "Beneficial" if ler > 1.0 else "Marginal"
        }

    def polyculture_productivity(self, crops: List[str], cultivation_area_ha: float) -> Dict:
        """
        Analyze polyculture system productivity.

        Args:
            crops: List of crops in polyculture
            cultivation_area_ha: Total area in hectares

        Returns:
            Polyculture productivity analysis

        Reference: Q6:99 - Multiple crop types in systems
        """
        if not crops:
            raise ValueError("At least one crop required")

        # Yield estimates (simplified)
        base_yields = {
            "wheat": 6000,
            "rice": 8000,
            "corn": 10000,
            "date_palm": 80000,
            "vegetables": 40000
        }

        total_yield_monoculture = 0
        total_yield_polyculture = 0
        crop_contributions = {}

        for crop in crops:
            base_yield = base_yields.get(crop, 5000)

            # Each crop takes (1/len(crops)) of the area
            crop_area = cultivation_area_ha / len(crops)

            # Monoculture yield (if using same area for single crop)
            mono_yield = base_yield * crop_area

            # Polyculture yield (reduced due to interspecific competition, but stabilized)
            poly_yield = base_yield * crop_area * 0.85

            total_yield_monoculture += mono_yield
            total_yield_polyculture += poly_yield

            crop_contributions[crop] = {
                "area_ha": round(crop_area, 2),
                "monoculture_yield_kg": round(mono_yield, 0),
                "polyculture_yield_kg": round(poly_yield, 0)
            }

        # Polyculture benefits
        productivity_ratio = total_yield_polyculture / total_yield_monoculture if total_yield_monoculture > 0 else 0

        # Risk reduction (Lower variance in diverse systems)
        yield_variance_monoculture = 20  # Percent (typical)
        yield_variance_polyculture = 12  # Percent (typical for polyculture)

        return {
            "crops": crops,
            "number_of_crops": len(crops),
            "total_cultivation_area_ha": cultivation_area_ha,
            "crop_contributions": crop_contributions,
            "total_monoculture_yield_kg": round(total_yield_monoculture, 0),
            "total_polyculture_yield_kg": round(total_yield_polyculture, 0),
            "productivity_ratio_polyculture_vs_monoculture": round(productivity_ratio, 2),
            "yield_variance_monoculture_percent": yield_variance_monoculture,
            "yield_variance_polyculture_percent": yield_variance_polyculture,
            "variance_reduction_percent": round((1 - yield_variance_polyculture / yield_variance_monoculture) * 100, 1),
            "system_resilience": "High - diverse systems buffer against losses",
            "recommendation": "Polyculture system recommended for sustainability"
        }

    def disease_resistance_distribution(self, resistances: Dict[str, Dict[str, float]]) -> Dict:
        """
        Analyze disease resistance across varieties.

        Args:
            resistances: Dict of variety names and their disease resistances

        Returns:
            Resistance distribution analysis

        Reference: Q31:20 - Distributed benefits across diversity
        """
        if not resistances:
            raise ValueError("Resistance data required")

        # Compile all diseases
        all_diseases = set()
        for var_resistances in resistances.values():
            all_diseases.update(var_resistances.keys())

        # Calculate average resistance for each disease
        disease_resistance_summary = {}
        for disease in all_diseases:
            resistances_for_disease = []
            varieties_with_resistance = []

            for variety, var_resistances in resistances.items():
                resistance = var_resistances.get(disease, 0.5)  # 0.5 = neutral
                resistances_for_disease.append(resistance)
                varieties_with_resistance.append((variety, resistance))

            avg_resistance = sum(resistances_for_disease) / len(resistances_for_disease)

            # Find best variety for this disease
            best_variety = max(varieties_with_resistance, key=lambda x: x[1])

            disease_resistance_summary[disease] = {
                "average_resistance": round(avg_resistance, 2),
                "best_variety": best_variety[0],
                "best_resistance": round(best_variety[1], 2),
                "coverage_quality": "Excellent" if avg_resistance < 0.3 else "Good" if avg_resistance < 0.5 else "Fair"
            }

        # Overall system resistance
        overall_coverage = sum(1 - d["average_resistance"] for d in disease_resistance_summary.values()) / len(disease_resistance_summary)

        return {
            "number_of_varieties": len(resistances),
            "varieties": list(resistances.keys()),
            "diseases_covered": len(all_diseases),
            "disease_resistance_summary": disease_resistance_summary,
            "overall_disease_coverage_percent": round(overall_coverage * 100, 1),
            "pathogen_pressure_risk": "Low" if overall_coverage > 0.70 else "Moderate" if overall_coverage > 0.50 else "High",
            "recommendation": "Diversification provides strong disease protection" if overall_coverage > 0.70 else "Consider additional resistant varieties"
        }


def demonstrate_crop_diversity():
    """Demonstrate Q6:99 crop variety benefits"""
    biodiversity = AgriculturalBiodiversity()

    print("=" * 60)
    print("Q6:99 CROP VARIETY DIVERSITY BENEFITS")
    print("=" * 60)

    result = biodiversity.crop_variety_benefits(
        "wheat",
        variety_list=["bread_wheat", "durum_wheat", "winter_wheat"]
    )

    print(f"Crop: {result['crop'].upper()}")
    print(f"Varieties: {', '.join(result['variety_list'])}")
    print(f"Diversity Score: {result['diversity_score_percent']:.1f}%")
    print(f"Diversity Level: {result['diversity_level']}")
    print(f"Resilience Benefit: {result['resilience_benefit']}")
    print()


def demonstrate_intercropping():
    """Demonstrate intercropping benefits"""
    biodiversity = AgriculturalBiodiversity()

    print("=" * 60)
    print("INTERCROPPING SYSTEM ANALYSIS")
    print("=" * 60)

    result = biodiversity.intercropping_benefits("wheat", "chickpea")

    print(f"System: {result['crop1']} + {result['crop2']}")
    print(f"Land Equivalent Ratio: {result['land_equivalent_ratio']:.2f}")
    print(f"Productivity: {result['productivity_percent_of_monoculture']:.1f}% of monoculture")
    print(f"Nitrogen Benefit: {result['nitrogen_fixation_benefit_percent']:.0f}%")
    print(f"Recommendation: {result['intercropping_recommendation']}")
    print()


if __name__ == "__main__":
    demonstrate_crop_diversity()
    demonstrate_intercropping()
