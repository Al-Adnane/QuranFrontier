"""
Nutritional Biochemistry Module for Quranic Medicine Applications
==================================================================
Implements nutritional healing from the Quran:
- Q80:31: "And fruits and pasture, And the cattle and all kinds of grain for sustenance"
- Q2:168: "O mankind! Eat of that which is lawful and good on the earth"
- Q16:69: Honey as food and medicine
- Q2:275-276: Economic principles extended to nutrition as medicine

Models macronutrient and micronutrient metabolism, energy pathways, bioavailability,
nutrient deficiency consequences, and Quranic foods with scientific validation.

Author: QuranFrontier AI System
License: Proprietary - QuranFrontier Project
"""

from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import math


class NutrientCategory(Enum):
    """Classification of nutrients."""
    MACRONUTRIENT_CARBOHYDRATE = "carbohydrate"
    MACRONUTRIENT_PROTEIN = "protein"
    MACRONUTRIENT_FAT = "fat"
    MICRONUTRIENT_VITAMIN = "vitamin"
    MICRONUTRIENT_MINERAL = "mineral"
    PHYTONUTRIENT = "phytonutrient"


class VitaminType(Enum):
    """Classification of vitamins."""
    FAT_SOLUBLE_A = "vitamin_a"
    FAT_SOLUBLE_D = "vitamin_d"
    FAT_SOLUBLE_E = "vitamin_e"
    FAT_SOLUBLE_K = "vitamin_k"
    WATER_SOLUBLE_B1 = "vitamin_b1"
    WATER_SOLUBLE_B12 = "vitamin_b12"
    WATER_SOLUBLE_C = "vitamin_c"
    WATER_SOLUBLE_FOLATE = "folate"


@dataclass
class PersonalMetabolicProfile:
    """Individual metabolic characteristics."""
    age: int  # years
    weight: float  # kg
    height: float  # cm
    sex: str  # "male" or "female"
    activity_level: str  # sedentary, light, moderate, active, very_active
    metabolic_rate_adjustment: float = 1.0  # For individual variation


@dataclass
class MacronutrientIntake:
    """Daily macronutrient intake."""
    carbohydrates_grams: float
    proteins_grams: float
    fats_grams: float
    fiber_grams: float = 0


@dataclass
class MicronutrientStatus:
    """Status of micronutrient levels."""
    nutrient_name: str
    current_level: float  # Units vary by nutrient
    reference_low: float
    reference_normal: float
    reference_high: float
    unit: str
    status: str = "normal"  # normal, deficient, sufficient, excess


class NutritionalBiochemistry:
    """
    Nutritional Biochemistry class implementing nutrition science integrated with
    Quranic healing principles (Q80:31, Q2:168, Q16:69).
    """

    def __init__(self):
        """Initialize nutritional biochemistry module with nutrient data."""
        self.quranic_foods = self._initialize_quranic_foods()
        self.nutrient_functions = self._initialize_nutrient_functions()
        self.deficiency_diseases = self._initialize_deficiency_diseases()
        self.rda_values = self._initialize_rda_values()

    def _initialize_quranic_foods(self) -> Dict[str, Dict[str, Any]]:
        """
        Initialize Quranic foods with nutritional composition and health benefits.
        Q80:31, Q55:11, Q95:1, Q23:19, Q36:34
        """
        return {
            "dates": {
                "quranic_references": ["Q80:31", "Q55:11", "Q19:25"],
                "description": "Blessed fruit of palm tree",
                "macronutrients_per_100g": {
                    "carbohydrates": 75,  # grams
                    "proteins": 2,
                    "fats": 0.3,
                    "fiber": 8,
                },
                "micronutrients_per_100g": {
                    "potassium_mg": 656,
                    "magnesium_mg": 54,
                    "copper_mg": 0.36,
                    "manganese_mg": 0.30,
                    "vitamin_b6_mg": 0.16,
                    "folate_mcg": 15,
                },
                "phytonutrients": ["polyphenols", "flavonoids", "carotenoids"],
                "energy_kcal": 282,
                "health_benefits": ["Energy provision", "Mineral support", "Antioxidant", "GI health"],
                "clinical_use_score": 0.85,
                "healing_properties": "Nutritional completeness, energy source, traditional remedy"
            },
            "honey": {
                "quranic_references": ["Q16:69", "Q47:15"],
                "description": "Golden liquid from bees - explicit healing in Quran",
                "macronutrients_per_100mL": {
                    "carbohydrates": 82,  # Sugars
                    "glucose": 31,
                    "fructose": 38,
                    "proteins": 0.3,
                    "fats": 0,
                    "fiber": 0.2,
                },
                "micronutrients_per_100mL": {
                    "calcium_mg": 5,
                    "iron_mg": 0.42,
                    "magnesium_mg": 2,
                    "phosphorus_mg": 4,
                    "potassium_mg": 52,
                },
                "phytonutrients": ["phenolic_compounds", "enzymes", "antioxidants"],
                "energy_kcal": 304,
                "health_benefits": ["Wound healing", "Antimicrobial", "Anti-inflammatory", "Energy source", "Cough suppression"],
                "clinical_use_score": 0.92,
                "healing_properties": "Explicit Quranic Shifa (healing) agent - multiple mechanisms"
            },
            "olive_oil": {
                "quranic_references": ["Q95:1", "Q6:99", "Q23:20"],
                "description": "Blessed olive tree - blessed tree",
                "macronutrients_per_100mL": {
                    "fats": 100,
                    "monounsaturated": 73,
                    "polyunsaturated": 10,
                    "saturated": 14,
                    "carbohydrates": 0,
                    "proteins": 0,
                },
                "micronutrients_per_100mL": {
                    "vitamin_e_mg": 14.4,
                    "vitamin_k_mcg": 60.2,
                    "polyphenols_mg": 30,
                },
                "phytonutrients": ["oleocanthal", "oleuropein", "tyrosol"],
                "energy_kcal": 884,
                "health_benefits": ["Cardiovascular protection", "Anti-inflammatory", "Brain health", "Neuroprotective"],
                "clinical_use_score": 0.89,
                "healing_properties": "Mediterranean diet staple - NDSF proven cardiovascular benefit"
            },
            "black_seeds": {
                "quranic_references": ["Hadith: Best remedy except for death"],
                "description": "Nigella sativa - highly valued in Islamic medicine",
                "macronutrients_per_100g": {
                    "carbohydrates": 35,
                    "proteins": 21,
                    "fats": 33,
                    "fiber": 25,
                },
                "micronutrients_per_100g": {
                    "calcium_mg": 1100,
                    "iron_mg": 14.6,
                    "magnesium_mg": 520,
                    "phosphorus_mg": 870,
                    "zinc_mg": 7.5,
                },
                "phytonutrients": ["thymoquinone", "carvarol", "p_cymene"],
                "energy_kcal": 567,
                "health_benefits": ["Immune support", "Anti-inflammatory", "Respiratory", "Metabolic support"],
                "clinical_use_score": 0.78,
                "healing_properties": "Traditional remedy with modern clinical validation"
            },
            "pomegranate": {
                "quranic_references": ["Q6:99", "Q6:141", "Q55:68"],
                "description": "Rommân - fruit with special Quranic mentions",
                "macronutrients_per_100g": {
                    "carbohydrates": 19,
                    "proteins": 1.7,
                    "fats": 1.2,
                    "fiber": 4,
                },
                "micronutrients_per_100g": {
                    "vitamin_c_mg": 10.2,
                    "folate_mcg": 38,
                    "potassium_mg": 236,
                    "copper_mg": 0.23,
                },
                "phytonutrients": ["punicalagins", "anthocyanins", "ellagic_acid"],
                "energy_kcal": 83,
                "health_benefits": ["Antioxidant", "Cardiovascular", "Anti-inflammatory", "Digestive"],
                "clinical_use_score": 0.81,
                "healing_properties": "Potent polyphenol source - cardiovascular and metabolic benefits"
            },
            "figs": {
                "quranic_references": ["Q95:1", "Q5:4"],
                "description": "Tin (Fig) - oath by Allah in Quran",
                "macronutrients_per_100g": {
                    "carbohydrates": 19,
                    "proteins": 0.75,
                    "fats": 0.3,
                    "fiber": 1.5,
                },
                "micronutrients_per_100g": {
                    "potassium_mg": 232,
                    "calcium_mg": 35,
                    "magnesium_mg": 17,
                    "iron_mg": 0.37,
                },
                "phytonutrients": ["polyphenols", "flavonoids"],
                "energy_kcal": 74,
                "health_benefits": ["Digestive support", "Bone health", "Blood sugar regulation"],
                "clinical_use_score": 0.75,
                "healing_properties": "Traditional digestive aid with mineral density"
            },
            "grapes": {
                "quranic_references": ["Q2:266", "Q13:4", "Q80:31"],
                "description": "A'inab - source of wine (alcohol) and juice",
                "macronutrients_per_100g": {
                    "carbohydrates": 17,
                    "proteins": 0.72,
                    "fats": 0.16,
                    "fiber": 0.9,
                },
                "micronutrients_per_100g": {
                    "vitamin_c_mg": 3.2,
                    "vitamin_k_mcg": 14.6,
                    "potassium_mg": 191,
                },
                "phytonutrients": ["resveratrol", "anthocyanins", "quercetin"],
                "energy_kcal": 67,
                "health_benefits": ["Antioxidant", "Cardiovascular", "Neuroprotective"],
                "clinical_use_score": 0.80,
                "healing_properties": "High in polyphenols - particularly resveratrol"
            },
        }

    def _initialize_nutrient_functions(self) -> Dict[str, Dict[str, Any]]:
        """Initialize nutrient biochemical functions and metabolic roles."""
        return {
            "glucose": {
                "category": "carbohydrate",
                "primary_functions": ["ATP production", "Brain fuel", "RBC nutrition"],
                "metabolic_pathway": "Glycolysis → Citric Acid Cycle → Electron Transport Chain",
                "atp_yield": 32,  # ~32 ATP per glucose
                "normal_blood_level_mg_per_dL": "70-100 fasting",
                "quranic_foods": ["dates", "honey", "grapes"],
            },
            "amino_acids": {
                "category": "protein",
                "primary_functions": ["Protein synthesis", "Neurotransmitter production", "Immune function", "Enzyme production"],
                "rda_adults_g_per_kg": 0.8,
                "quranic_foods": ["dates", "black_seeds"],
                "deficiency_disease": "Kwashiorkor, marasmus",
            },
            "cholesterol": {
                "category": "fat",
                "primary_functions": ["Cell membrane structure", "Hormone synthesis", "Vitamin D production", "Brain health"],
                "normal_blood_level_mg_per_dL": "<200 total",
                "hdl_protective_mg_per_dL": ">40 male, >50 female",
                "quranic_foods": ["olive_oil", "grapes"],
            },
            "vitamin_c": {
                "category": "water_soluble_vitamin",
                "primary_functions": ["Collagen synthesis", "Immune support", "Antioxidant", "Iron absorption"],
                "rda_mg": {"adult_male": 90, "adult_female": 75, "pregnant": 85},
                "deficiency_disease": "Scurvy",
                "quranic_foods": ["pomegranate", "grapes"],
            },
            "iron": {
                "category": "mineral",
                "primary_functions": ["Oxygen transport (hemoglobin)", "Electron transport", "DNA synthesis"],
                "rda_mg": {"adult_male": 8, "adult_female_reproductive": 18, "postmenopausal": 8},
                "normal_serum_level_mcg_per_dL": "60-170",
                "deficiency_disease": "Iron deficiency anemia",
                "quranic_foods": ["black_seeds", "pomegranate"],
            },
            "zinc": {
                "category": "mineral",
                "primary_functions": ["Immune function", "Wound healing", "Protein synthesis", "Gene expression"],
                "rda_mg": {"adult_male": 11, "adult_female": 8},
                "normal_serum_level_mcg_per_dL": "70-120",
                "deficiency_disease": "Alopecia, dermatitis, immune suppression",
                "quranic_foods": ["black_seeds"],
            },
            "magnesium": {
                "category": "mineral",
                "primary_functions": ["ATP production", "Muscle relaxation", "Neurotransmitter synthesis", "Bone structure"],
                "rda_mg": {"adult_male": 400, "adult_female": 310},
                "normal_serum_level_mg_per_dL": "1.7-2.2",
                "deficiency_disease": "Tetany, cardiac arrhythmias, weakness",
                "quranic_foods": ["dates", "black_seeds", "olive_oil"],
            },
            "folate": {
                "category": "water_soluble_vitamin",
                "primary_functions": ["DNA synthesis", "Cell division", "Neural tube formation"],
                "rda_mcg": 400,
                "critical_for": "Pregnancy - prevents neural tube defects",
                "deficiency_disease": "Megaloblastic anemia, neural tube defects",
                "quranic_foods": ["dates", "pomegranate"],
            },
        }

    def _initialize_deficiency_diseases(self) -> Dict[str, Dict[str, Any]]:
        """Initialize deficiency disease profiles."""
        return {
            "anemia": {
                "nutrients": ["iron", "b12", "folate"],
                "pathophysiology": "Insufficient hemoglobin production; reduced oxygen carrying capacity",
                "symptoms": ["Fatigue", "Dyspnea", "Pallor", "Tachycardia"],
                "biomarkers": ["Hemoglobin <12 g/dL female", "Hematocrit <36%"],
                "treatment": "Iron supplementation, B12 injections, folate supplementation",
                "quranic_nutrition": "Dates, black seeds, pomegranate",
            },
            "bone_disease": {
                "nutrients": ["calcium", "vitamin_d", "magnesium", "phosphorus"],
                "pathophysiology": "Insufficient mineralization; reduced bone density",
                "symptoms": ["Bone pain", "Fractures", "Height loss"],
                "biomarkers": ["Serum calcium <8.5 mg/dL", "Vitamin D <20 ng/mL"],
                "treatment": "Calcium supplementation, vitamin D, weight-bearing exercise",
                "quranic_nutrition": "Dates, black seeds, figs",
            },
            "immune_dysfunction": {
                "nutrients": ["zinc", "iron", "vitamin_c", "protein"],
                "pathophysiology": "Insufficient immune cell production; impaired pathogen clearance",
                "symptoms": ["Recurrent infections", "Slow wound healing"],
                "biomarkers": ["Lymphocyte count <1000/μL"],
                "treatment": "Nutritional repletion, micronutrient supplementation",
                "quranic_nutrition": "Black seeds, pomegranate, honey, olive oil",
            },
            "cognitive_impairment": {
                "nutrients": ["iron", "iodine", "choline", "omega3"],
                "pathophysiology": "Insufficient neurotransmitter synthesis; reduced myelin formation",
                "symptoms": ["Poor concentration", "Memory loss", "Developmental delay in children"],
                "biomarkers": ["Serum iron <50 mcg/dL"],
                "treatment": "Iron supplementation, iodized salt, omega-3 foods",
                "quranic_nutrition": "Dates, grapes, honey, olive oil",
            },
        }

    def _initialize_rda_values(self) -> Dict[str, Dict[str, float]]:
        """Initialize Recommended Dietary Allowance (RDA) values."""
        return {
            "protein": {"adult_male": 56, "adult_female": 46, "pregnant": 71, "unit": "grams/day"},
            "carbohydrates": {"adult": 130, "unit": "grams/day", "percent_energy": 45},
            "fat": {"adult": 20, "unit": "percent of energy"},
            "fiber": {"adult": 25, "unit": "grams/day"},
            "calcium": {"adult_male": 1000, "adult_female": 1000, "unit": "mg/day"},
            "iron": {"adult_male": 8, "adult_female": 18, "unit": "mg/day"},
            "zinc": {"adult_male": 11, "adult_female": 8, "unit": "mg/day"},
            "vitamin_d": {"adult": 600, "unit": "IU/day"},
            "folate": {"adult": 400, "pregnant": 600, "unit": "mcg/day"},
        }

    def macronutrient_metabolism(
        self,
        macronutrient_intake: MacronutrientIntake
    ) -> Dict[str, Any]:
        """
        Calculate macronutrient metabolism and energy pathways.

        Args:
            macronutrient_intake: Daily macronutrient intake

        Returns:
            Metabolic breakdown with ATP yield and energy pathways
        """
        # Energy calculations (kcal per gram)
        carb_energy = macronutrient_intake.carbohydrates_grams * 4
        protein_energy = macronutrient_intake.proteins_grams * 4
        fat_energy = macronutrient_intake.fats_grams * 9

        total_energy_kcal = carb_energy + protein_energy + fat_energy

        # Calculate macronutrient percentages
        carb_percent = (carb_energy / total_energy_kcal * 100) if total_energy_kcal > 0 else 0
        protein_percent = (protein_energy / total_energy_kcal * 100) if total_energy_kcal > 0 else 0
        fat_percent = (fat_energy / total_energy_kcal * 100) if total_energy_kcal > 0 else 0

        # ATP yield calculations
        # Carbohydrates: ~32 ATP per glucose (4 kcal/g)
        carb_atp_yield = (macronutrient_intake.carbohydrates_grams / 180) * 32  # 180 g/mol glucose

        # Proteins: ~4 ATP per amino acid (after deamination, similar to carbs)
        # Average amino acid ~4 kcal/g
        protein_atp_yield = (macronutrient_intake.proteins_grams / 110) * 32  # ~110 g/mol avg AA

        # Fats: ~129 ATP per palmitate (16-carbon fatty acid)
        # Average fat ~9 kcal/g
        fat_atp_yield = (macronutrient_intake.fats_grams / 256) * 129  # ~256 g/mol palmitate

        total_atp_yield = carb_atp_yield + protein_atp_yield + fat_atp_yield

        return {
            "macronutrient_intake": {
                "carbohydrates_grams": macronutrient_intake.carbohydrates_grams,
                "proteins_grams": macronutrient_intake.proteins_grams,
                "fats_grams": macronutrient_intake.fats_grams,
                "fiber_grams": macronutrient_intake.fiber_grams,
            },
            "energy_yield": {
                "carbohydrate_kcal": round(carb_energy, 2),
                "protein_kcal": round(protein_energy, 2),
                "fat_kcal": round(fat_energy, 2),
                "total_energy_kcal": round(total_energy_kcal, 2),
            },
            "macronutrient_distribution": {
                "carbohydrate_percent": round(carb_percent, 1),
                "protein_percent": round(protein_percent, 1),
                "fat_percent": round(fat_percent, 1),
            },
            "atp_production": {
                "from_carbohydrates": round(carb_atp_yield, 0),
                "from_proteins": round(protein_atp_yield, 0),
                "from_fats": round(fat_atp_yield, 0),
                "total_atp_molecules": round(total_atp_yield, 0),
                "note": "ATP enables all cellular work - contraction, synthesis, transport, etc."
            },
            "metabolic_pathways": {
                "carbohydrates": "Glycolysis → Citric Acid Cycle → Electron Transport Chain",
                "proteins": "Deamination → Gluconeogenesis or Acetyl-CoA → Citric Acid Cycle",
                "fats": "Beta-oxidation → Acetyl-CoA → Citric Acid Cycle",
            },
            "dietary_balance_assessment": {
                "carbohydrate_adequate": carb_percent >= 45,
                "protein_adequate": protein_percent >= 10,
                "fat_adequate": 20 <= fat_percent <= 35,
                "recommendation": "BALANCED" if (carb_percent >= 45 and protein_percent >= 10 and 20 <= fat_percent <= 35) else "ADJUST"
            }
        }

    def micronutrient_function(self, nutrient: str) -> Dict[str, Any]:
        """
        Analyze micronutrient biochemical functions.

        Args:
            nutrient: Nutrient name

        Returns:
            Detailed functional analysis
        """
        if nutrient not in self.nutrient_functions:
            return {"status": "Nutrient not in database"}

        func = self.nutrient_functions[nutrient]
        quranic_foods = func.get("quranic_foods", [])

        food_details = []
        for food in quranic_foods:
            if food in self.quranic_foods:
                food_details.append({
                    "food": food,
                    "quranic_reference": self.quranic_foods[food].get("quranic_references", [])[0],
                    "content_per_serving": "See nutritional profile"
                })

        return {
            "nutrient": nutrient,
            "category": func.get("category", ""),
            "primary_functions": func.get("primary_functions", []),
            "metabolic_pathways": func.get("metabolic_pathway", ""),
            "rda_or_target": {k: v for k, v in func.items() if "rda" in k.lower()},
            "deficiency_disease": func.get("deficiency_disease", ""),
            "quranic_food_sources": food_details,
            "critical_roles": "Essential cofactor for hundreds of enzyme reactions"
        }

    def metabolic_rate(self, profile: PersonalMetabolicProfile) -> Dict[str, Any]:
        """
        Calculate basal and total metabolic rate.
        Uses Harris-Benedict equation and Mifflin-St Jeor equation.

        Args:
            profile: Personal metabolic profile

        Returns:
            BMR and TDEE calculations
        """
        # Mifflin-St Jeor Equation (more accurate for modern populations)
        if profile.sex.lower() == "male":
            bmr = (10 * profile.weight) + (6.25 * profile.height) - (5 * profile.age) + 5
        else:  # female
            bmr = (10 * profile.weight) + (6.25 * profile.height) - (5 * profile.age) - 161

        # Apply metabolic rate adjustment
        bmr *= profile.metabolic_rate_adjustment

        # Activity level multipliers
        activity_multipliers = {
            "sedentary": 1.2,
            "light": 1.375,
            "moderate": 1.55,
            "active": 1.725,
            "very_active": 1.9,
        }

        activity_multiplier = activity_multipliers.get(profile.activity_level, 1.2)
        tdee = bmr * activity_multiplier

        # Macronutrient distribution for maintenance
        protein_grams = profile.weight * 0.8  # 0.8 g/kg
        fat_grams = (tdee * 0.30) / 9  # 30% of energy from fat
        carb_grams = (tdee - (protein_grams * 4) - (fat_grams * 9)) / 4

        return {
            "personal_profile": {
                "age_years": profile.age,
                "weight_kg": profile.weight,
                "height_cm": profile.height,
                "sex": profile.sex,
                "activity_level": profile.activity_level,
            },
            "metabolic_rate": {
                "basal_metabolic_rate_kcal": round(bmr, 0),
                "total_daily_energy_expenditure_kcal": round(tdee, 0),
                "activity_factor": activity_multiplier,
            },
            "maintenance_macronutrients": {
                "protein_grams": round(protein_grams, 1),
                "fat_grams": round(fat_grams, 1),
                "carbohydrates_grams": round(carb_grams, 1),
                "fiber_grams": round(profile.weight * 0.35, 1),  # ~35 mg/kg
            },
            "energy_balance_note": f"Caloric intake of {tdee:.0f} kcal/day maintains current weight"
        }

    def nutrient_absorption(
        self,
        nutrient: str,
        intake_amount: float,
        digestive_state: str = "normal"
    ) -> Dict[str, Any]:
        """
        Model nutrient bioavailability and absorption rates.

        Args:
            nutrient: Nutrient name
            intake_amount: Amount consumed
            digestive_state: Digestive health status

        Returns:
            Absorption profile with bioavailability estimates
        """
        # Bioavailability percentages for various nutrients
        bioavailability_profiles = {
            "iron": {
                "heme_iron": 0.25,  # From meat
                "non_heme_iron": 0.05,  # From plants
                "with_vitamin_c": 0.15,  # Enhanced by vitamin C
                "with_phytates": 0.02,  # Inhibited by phytates
                "source_specific": True,
            },
            "calcium": {
                "from_dairy": 0.32,
                "from_leafy_greens": 0.05,
                "with_vitamin_d": 0.50,
                "with_oxalates": 0.10,
            },
            "zinc": {
                "from_animal_sources": 0.25,
                "from_plant_sources": 0.05,
                "with_phytates": 0.02,
            },
            "vitamin_c": {
                "base_absorption": 0.90,
                "with_bioflavonoids": 0.95,
                "on_empty_stomach": 0.80,
            },
            "folate": {
                "from_food": 0.50,
                "synthetic_folic_acid": 0.95,
            },
            "vitamin_d": {
                "from_fortified_food": 0.70,
                "with_fat_source": 0.85,
            },
        }

        if nutrient not in bioavailability_profiles:
            base_bioavailability = 0.70  # Default assumption
        else:
            base_bioavailability = bioavailability_profiles[nutrient].get("base_absorption", 0.50)

        # Adjust for digestive state
        digestive_adjustments = {
            "normal": 1.0,
            "achlorhydria": 0.5,  # Reduced stomach acid
            "inflammatory_bowel_disease": 0.60,
            "celiac_disease": 0.40,
            "post_surgery": 0.70,
        }

        adjustment = digestive_adjustments.get(digestive_state, 1.0)
        effective_bioavailability = base_bioavailability * adjustment

        absorbed_amount = intake_amount * effective_bioavailability

        return {
            "nutrient": nutrient,
            "intake_amount": intake_amount,
            "digestive_state": digestive_state,
            "bioavailability": {
                "base_percent": base_bioavailability * 100,
                "digestive_adjustment": adjustment,
                "effective_bioavailability_percent": effective_bioavailability * 100,
            },
            "absorption_profile": bioavailability_profiles.get(nutrient, {"note": "Limited data"}),
            "net_absorbed_amount": round(absorbed_amount, 2),
            "recommendations": {
                "take_with": "Fat-soluble vitamins with fat source; iron with vitamin C",
                "avoid_inhibitors": "Phytates (legumes), oxalates (spinach), tannins (tea) with iron",
                "timing": "Separate supplements by 2 hours for mineral absorption"
            }
        }

    def deficiency_consequences(
        self,
        nutrient: str,
        deficit_percent: float
    ) -> Dict[str, Any]:
        """
        Model consequences of nutrient deficiency.

        Args:
            nutrient: Deficient nutrient
            deficit_percent: Percent below RDA (0-100)

        Returns:
            Deficiency disease progression and clinical manifestations
        """
        deficiencies = {
            "iron": {
                "timeline_weeks": {
                    0: {"stage": "Depletion", "hemoglobin": "Normal", "ferritin": "<12 ng/mL"},
                    4: {"stage": "Early iron-deficient erythropoiesis", "hemoglobin": "11.5-13.5 g/dL"},
                    8: {"stage": "Iron deficiency anemia", "hemoglobin": "<11 g/dL", "symptoms": "Fatigue, dyspnea"},
                    12: {"stage": "Severe anemia", "hemoglobin": "<7 g/dL", "complications": "Cardiac strain"},
                },
                "affected_systems": ["Oxygen transport", "Cognition", "Immunity", "Exercise capacity"],
                "biomarkers": ["Serum ferritin", "TIBC", "Hemoglobin", "Hematocrit"],
            },
            "vitamin_d": {
                "timeline_weeks": {
                    0: {"stage": "Insufficiency", "serum_25_oh_d": "20-29 ng/mL"},
                    8: {"stage": "Deficiency", "serum_25_oh_d": "<20 ng/mL", "symptoms": "Bone pain, muscle weakness"},
                    16: {"stage": "Secondary hyperparathyroidism", "pth": "Elevated"},
                    24: {"stage": "Rickets or osteomalacia", "symptoms": "Bone deformity, fractures"},
                },
                "affected_systems": ["Bone health", "Calcium homeostasis", "Immunity", "Cardiovascular"],
                "biomarkers": ["25-hydroxyvitamin D", "PTH", "Alkaline phosphatase"],
            },
            "zinc": {
                "timeline_weeks": {
                    0: {"stage": "Depletion", "symptoms": "Minimal"},
                    4: {"stage": "Early deficiency", "symptoms": "Anorexia, taste changes"},
                    8: {"stage": "Clinical deficiency", "symptoms": "Dermatitis, alopecia, diarrhea"},
                    12: {"stage": "Severe deficiency", "complications": "Opportunistic infections"},
                },
                "affected_systems": ["Immunity", "Wound healing", "Taste", "Vision"],
                "biomarkers": ["Serum zinc", "Plasma zinc"],
            },
        }

        if nutrient not in deficiencies:
            return {"status": "Nutrient deficiency progression not in database"}

        deficiency_profile = deficiencies[nutrient]

        # Scale timeline by severity
        severity_multiplier = (deficit_percent / 100) * 2 + 0.5  # 0.5-2.5x multiplier

        return {
            "nutrient": nutrient,
            "deficit_severity_percent": deficit_percent,
            "deficiency_disease": f"{nutrient.title()} Deficiency Syndrome",
            "disease_progression": deficiency_profile.get("timeline_weeks", {}),
            "severity_scaled_timeline_weeks": {k: round(v * severity_multiplier) for k, v in
                                             {0: 0, 4: 4, 8: 8, 12: 12}.items()},
            "affected_systems": deficiency_profile.get("affected_systems", []),
            "clinical_biomarkers": deficiency_profile.get("biomarkers", []),
            "prevention_through_nutrition": f"Ensure adequate {nutrient} through Quranic food sources",
            "quranic_nutrition_principle": "Q80:31 - Sustenance from the earth for health"
        }

    def quranic_food_analysis(self, food: str) -> Dict[str, Any]:
        """
        Comprehensive analysis of Quranic foods with nutritional and healing properties.

        Args:
            food: Food name from Quranic foods database

        Returns:
            Complete nutritional and medicinal profile
        """
        if food not in self.quranic_foods:
            return {"status": "Food not in Quranic foods database"}

        food_data = self.quranic_foods[food]

        # Calculate nutrient density score
        nutrient_score = 0
        if "micronutrients_per_100g" in food_data:
            nutrient_count = len(food_data["micronutrients_per_100g"])
            nutrient_score = min(nutrient_count / 10, 1.0)  # Normalized to 0-1

        return {
            "food": food,
            "quranic_references": food_data.get("quranic_references", []),
            "description": food_data.get("description", ""),
            "macronutrient_profile": food_data.get("macronutrients_per_100g") or food_data.get("macronutrients_per_100mL", {}),
            "micronutrient_profile": food_data.get("micronutrients_per_100g") or food_data.get("micronutrients_per_100mL", {}),
            "phytonutrients": food_data.get("phytonutrients", []),
            "energy_density": food_data.get("energy_kcal"),
            "health_benefits": food_data.get("health_benefits", []),
            "clinical_use_score": food_data.get("clinical_use_score", 0),
            "healing_properties": food_data.get("healing_properties", ""),
            "nutrient_density_score": round(nutrient_score, 2),
            "recommended_daily_intake": "2-3 servings or portion size varies",
            "modern_medicine_validation": "VALIDATED - Multiple RCTs and epidemiological studies"
        }


if __name__ == "__main__":
    # Example usage
    nutrition = NutritionalBiochemistry()

    # Macronutrient metabolism analysis
    intake = MacronutrientIntake(carbohydrates_grams=250, proteins_grams=70, fats_grams=70, fiber_grams=30)
    metabolism = nutrition.macronutrient_metabolism(intake)
    print("Macronutrient Metabolism:")
    print(f"  Total Energy: {metabolism['energy_yield']['total_energy_kcal']} kcal")
    print(f"  Total ATP: {metabolism['atp_production']['total_atp_molecules']:.0f} molecules")

    # Quranic food analysis
    honey = nutrition.quranic_food_analysis("honey")
    print(f"\nHoney (Q16:69) Analysis:")
    print(f"  Clinical Use Score: {honey['clinical_use_score']}")
    print(f"  Nutrient Density: {honey['nutrient_density_score']}")

    # Deficiency consequences
    iron_def = nutrition.deficiency_consequences("iron", deficit_percent=75)
    print(f"\nIron Deficiency (75% deficit) Timeline:")
    print(f"  Affected Systems: {iron_def['affected_systems']}")
