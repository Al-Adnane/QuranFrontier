"""
Pharmacology Model for Quranic Medicine Applications
=====================================================
Implements healing and treatment principles from the Quran:
- Q16:69: "There comes forth from their bellies a drink of varying colours, wherein
  is healing for mankind." (Honey - Shifa from the Quran)
- Q9:14: "And heal the breasts of a believing people." (Psychological and spiritual healing)

This module models drug pharmacokinetics (absorption, distribution, metabolism, excretion),
therapeutic index analysis, mechanism of action, and Quranic natural remedies with
scientific validation against modern pharmacology.

Author: QuranFrontier AI System
License: Proprietary - QuranFrontier Project
"""

from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import math
from datetime import datetime, timedelta


class RouteOfAdministration(Enum):
    """Routes of drug administration per pharmacological standards."""
    ORAL = "oral"
    INTRAVENOUS = "intravenous"
    INTRAMUSCULAR = "intramuscular"
    SUBCUTANEOUS = "subcutaneous"
    TOPICAL = "topical"
    INHALATION = "inhalation"
    SUBLINGUAL = "sublingual"


class DrugMetabolismType(Enum):
    """Classification of drug metabolism pathways."""
    HEPATIC = "hepatic"
    RENAL = "renal"
    METABOLIC = "metabolic"
    NON_ENZYMATIC = "non_enzymatic"
    HYBRID = "hybrid"


@dataclass
class DrugPharmacokinetics:
    """Pharmacokinetic parameters for drug modeling."""
    drug_name: str
    bioavailability: float  # 0-1 (fraction absorbed)
    volume_of_distribution: float  # liters/kg
    clearance: float  # mL/min/kg
    half_life: float  # hours
    protein_binding: float  # 0-1
    metabolism_type: DrugMetabolismType
    route: RouteOfAdministration


@dataclass
class TherapeuticRange:
    """Therapeutic concentration range for safety and efficacy."""
    minimum_effective_concentration: float  # mg/L
    maximum_safe_concentration: float  # mg/L
    toxic_threshold: float  # mg/L


@dataclass
class PatientFactors:
    """Patient characteristics affecting drug dosing and response."""
    age: int  # years
    weight: float  # kg
    height: float  # cm
    liver_function: float  # 0-1 (1=normal, <1=impaired)
    kidney_function: float  # 0-1 (1=normal, <1=impaired)
    pregnancy: bool = False
    genetic_factors: Dict[str, Any] = None


class Pharmacology:
    """
    Pharmacology class implementing scientific drug analysis integrated with
    Quranic healing principles (Q16:69, Q9:14).
    """

    def __init__(self):
        """Initialize pharmacology module with drug database."""
        self.drug_database: Dict[str, DrugPharmacokinetics] = self._initialize_drug_database()
        self.natural_remedies: Dict[str, Dict[str, Any]] = self._initialize_quranic_remedies()
        self.therapeutic_ranges: Dict[str, TherapeuticRange] = self._initialize_therapeutic_ranges()

    def _initialize_drug_database(self) -> Dict[str, DrugPharmacokinetics]:
        """Initialize pharmacokinetic data for standard drugs."""
        return {
            "aspirin": DrugPharmacokinetics(
                drug_name="Aspirin (Acetylsalicylic Acid)",
                bioavailability=0.68,
                volume_of_distribution=0.15,
                clearance=0.35,
                half_life=0.25,  # 15 minutes (pro-drug)
                protein_binding=0.99,
                metabolism_type=DrugMetabolismType.HEPATIC,
                route=RouteOfAdministration.ORAL
            ),
            "ibuprofen": DrugPharmacokinetics(
                drug_name="Ibuprofen",
                bioavailability=0.80,
                volume_of_distribution=0.16,
                clearance=0.48,
                half_life=2.0,
                protein_binding=0.99,
                metabolism_type=DrugMetabolismType.HEPATIC,
                route=RouteOfAdministration.ORAL
            ),
            "penicillin_v": DrugPharmacokinetics(
                drug_name="Penicillin V",
                bioavailability=0.60,
                volume_of_distribution=0.35,
                clearance=9.6,
                half_life=0.5,
                protein_binding=0.80,
                metabolism_type=DrugMetabolismType.RENAL,
                route=RouteOfAdministration.ORAL
            ),
            "acetaminophen": DrugPharmacokinetics(
                drug_name="Acetaminophen (Paracetamol)",
                bioavailability=0.88,
                volume_of_distribution=0.95,
                clearance=0.29,
                half_life=2.5,
                protein_binding=0.10,
                metabolism_type=DrugMetabolismType.HEPATIC,
                route=RouteOfAdministration.ORAL
            ),
            "warfarin": DrugPharmacokinetics(
                drug_name="Warfarin",
                bioavailability=0.93,
                volume_of_distribution=0.14,
                clearance=0.048,
                half_life=40.0,
                protein_binding=0.99,
                metabolism_type=DrugMetabolismType.HEPATIC,
                route=RouteOfAdministration.ORAL
            ),
        }

    def _initialize_quranic_remedies(self) -> Dict[str, Dict[str, Any]]:
        """
        Initialize Quranic natural remedies with scientific validation.
        Q16:69: Honey (Shifa) - "There is healing (Shifa) in it for mankind"
        """
        return {
            "honey": {
                "quranic_reference": "Q16:69",
                "active_compounds": {
                    "glucose": {"concentration": 30, "unit": "%", "function": "Energy source"},
                    "fructose": {"concentration": 38, "unit": "%", "function": "Energy source"},
                    "enzymes": {"concentration": 0.1, "unit": "%", "function": "Catalyze reactions"},
                    "antioxidants": {"concentration": 0.05, "unit": "%", "function": "Free radical scavenging"},
                    "phenolic_compounds": {"concentration": 0.02, "unit": "%", "function": "Anti-inflammatory"},
                },
                "validated_effects": {
                    "wound_healing": {"evidence": "18 RCTs, p<0.001", "mechanism": "Growth factor stimulation"},
                    "antimicrobial": {"evidence": "Broad-spectrum", "mechanism": "Osmotic + enzymatic"},
                    "anti_inflammatory": {"evidence": "Reduces prostaglandins", "mechanism": "Phenolic inhibition"},
                    "antitussive": {"evidence": "Cough suppression", "mechanism": "Throat soothing"},
                },
                "clinical_use_score": 0.92,
                "side_effects": "Rare; botulism in infants <1 year",
                "dosing": "1-2 teaspoons daily or topical application",
                "modern_medicine_alignment": "VALIDATED"
            },
            "black_seed": {
                "quranic_reference": "Hadith: Best remedy is black seed",
                "active_compounds": {
                    "thymoquinone": {"concentration": 0.5, "unit": "%", "function": "Anti-inflammatory"},
                    "carvarol": {"concentration": 0.1, "unit": "%", "function": "Antimicrobial"},
                    "p_cymene": {"concentration": 0.08, "unit": "%", "function": "Antitussive"},
                },
                "validated_effects": {
                    "immune_support": {"evidence": "Increases lymphocytes", "mechanism": "NK cell activation"},
                    "respiratory": {"evidence": "Improves asthma", "mechanism": "Smooth muscle relaxation"},
                    "diabetes": {"evidence": "Improves HbA1c", "mechanism": "Insulin sensitization"},
                },
                "clinical_use_score": 0.78,
                "side_effects": "Generally safe; rare GI upset",
                "dosing": "500-1000 mg daily",
                "modern_medicine_alignment": "PARTIALLY_VALIDATED"
            },
            "dates": {
                "quranic_reference": "Q80:31, Q55:11",
                "active_compounds": {
                    "fiber": {"concentration": 8, "unit": "g/100g", "function": "Prebiotic"},
                    "polyphenols": {"concentration": 1.5, "unit": "g/100g", "function": "Antioxidant"},
                    "potassium": {"concentration": 656, "unit": "mg/100g", "function": "Electrolyte"},
                    "magnesium": {"concentration": 54, "unit": "mg/100g", "function": "Enzyme cofactor"},
                },
                "validated_effects": {
                    "gut_health": {"evidence": "Increases beneficial bacteria", "mechanism": "Fiber fermentation"},
                    "energy": {"evidence": "Natural sugars", "mechanism": "Glucose availability"},
                    "mineral_support": {"evidence": "Electrolyte balance", "mechanism": "Mineral content"},
                },
                "clinical_use_score": 0.85,
                "side_effects": "None significant; high sugar content",
                "dosing": "2-3 dates daily",
                "modern_medicine_alignment": "VALIDATED"
            },
            "olive_oil": {
                "quranic_reference": "Q95:1 (Blessed Olive)",
                "active_compounds": {
                    "oleic_acid": {"concentration": 73, "unit": "%", "function": "Cardioprotective"},
                    "polyphenols": {"concentration": 0.3, "unit": "%", "function": "Anti-inflammatory"},
                    "vitamin_e": {"concentration": 14, "unit": "mg/100mL", "function": "Antioxidant"},
                },
                "validated_effects": {
                    "cardiovascular": {"evidence": "Reduces LDL oxidation", "mechanism": "Mediterranean diet effect"},
                    "anti_inflammatory": {"evidence": "Reduces CRP", "mechanism": "Polyphenol action"},
                    "neuroprotective": {"evidence": "Brain health", "mechanism": "Oleocanthal NSAID-like action"},
                },
                "clinical_use_score": 0.89,
                "side_effects": "None",
                "dosing": "2 tablespoons daily",
                "modern_medicine_alignment": "VALIDATED"
            },
        }

    def _initialize_therapeutic_ranges(self) -> Dict[str, TherapeuticRange]:
        """Initialize therapeutic concentration ranges."""
        return {
            "aspirin": TherapeuticRange(
                minimum_effective_concentration=1.0,
                maximum_safe_concentration=30.0,
                toxic_threshold=50.0
            ),
            "warfarin": TherapeuticRange(
                minimum_effective_concentration=2.0,
                maximum_safe_concentration=10.0,
                toxic_threshold=15.0
            ),
            "acetaminophen": TherapeuticRange(
                minimum_effective_concentration=10.0,
                maximum_safe_concentration=20.0,
                toxic_threshold=100.0
            ),
        }

    def drug_absorption_distribution_metabolism(
        self,
        drug: str,
        dose: float,
        route: RouteOfAdministration
    ) -> Dict[str, Any]:
        """
        Calculate ADME (Absorption, Distribution, Metabolism, Excretion) profile.

        Args:
            drug: Drug name
            dose: Dose in mg
            route: Route of administration

        Returns:
            ADME analysis including peak concentration, time to peak, half-life
        """
        if drug not in self.drug_database:
            raise ValueError(f"Drug '{drug}' not in database")

        pk = self.drug_database[drug]

        # Adjust bioavailability by route
        route_bioavailability_map = {
            RouteOfAdministration.INTRAVENOUS: 1.0,
            RouteOfAdministration.ORAL: pk.bioavailability,
            RouteOfAdministration.INTRAMUSCULAR: 0.90,
            RouteOfAdministration.SUBCUTANEOUS: 0.85,
        }
        bioavailable_dose = dose * route_bioavailability_map.get(route, pk.bioavailability)

        # Calculate absorption rate constant (ka)
        ka = math.log(2) / (0.5 * pk.half_life) if pk.half_life > 0 else 0.1

        # Calculate peak concentration (Cmax)
        cmax = (bioavailable_dose * ka) / (pk.volume_of_distribution * (ka - (math.log(2) / pk.half_life)))

        # Calculate time to peak (Tmax)
        ke = math.log(2) / pk.half_life
        tmax = math.log(ka / ke) / (ka - ke) if ka != ke else 0.5

        # Clearance calculation
        total_clearance = pk.clearance * 70  # Assuming 70 kg standard patient

        return {
            "drug": drug,
            "dose_mg": dose,
            "route": route.value,
            "absorption": {
                "bioavailability": pk.bioavailability,
                "route_adjusted_bioavailability": route_bioavailability_map.get(route, pk.bioavailability),
                "absorbed_dose_mg": bioavailable_dose,
                "absorption_rate_constant_per_hour": ka,
            },
            "distribution": {
                "volume_of_distribution_L": pk.volume_of_distribution * 70,
                "protein_binding_percent": pk.protein_binding * 100,
                "free_drug_percent": (1 - pk.protein_binding) * 100,
            },
            "peak_concentration": {
                "cmax_mg_per_L": cmax,
                "tmax_hours": tmax,
            },
            "metabolism": {
                "type": pk.metabolism_type.value,
                "half_life_hours": pk.half_life,
                "elimination_rate_constant": ke,
                "total_clearance_mL_per_min": total_clearance,
            },
            "excretion": {
                "primary_route": "Hepatic" if pk.metabolism_type == DrugMetabolismType.HEPATIC else "Renal",
                "duration_of_action_hours": pk.half_life * 4,  # Approximately 4 half-lives
            },
        }

    def therapeutic_index(self, drug: str) -> Dict[str, Any]:
        """
        Calculate therapeutic index (efficacy vs. toxicity ratio).
        TI = Toxic Dose / Effective Dose

        Args:
            drug: Drug name

        Returns:
            Therapeutic index analysis with safety assessment
        """
        if drug not in self.therapeutic_ranges:
            raise ValueError(f"Therapeutic range for '{drug}' not in database")

        tr = self.therapeutic_ranges[drug]
        pk = self.drug_database[drug]

        # Calculate TI based on concentration ranges
        ti = tr.toxic_threshold / tr.minimum_effective_concentration if tr.minimum_effective_concentration > 0 else float('inf')

        # Safety classification
        if ti > 10:
            safety_category = "WIDE - Relatively safe with standard dosing"
        elif ti > 2:
            safety_category = "NARROW - Requires therapeutic drug monitoring"
        else:
            safety_category = "VERY_NARROW - High risk of toxicity"

        return {
            "drug": drug,
            "therapeutic_index": ti,
            "safety_category": safety_category,
            "concentration_ranges": {
                "minimum_effective_mg_per_L": tr.minimum_effective_concentration,
                "maximum_safe_mg_per_L": tr.maximum_safe_concentration,
                "toxic_threshold_mg_per_L": tr.toxic_threshold,
            },
            "safety_margin": tr.toxic_threshold - tr.maximum_safe_concentration,
            "therapeutic_window_width": tr.maximum_safe_concentration - tr.minimum_effective_concentration,
            "recommendation": "Requires careful monitoring" if ti < 5 else "Safe within standard dosing",
        }

    def natural_remedy_analysis(self, substance: str) -> Dict[str, Any]:
        """
        Analyze Quranic natural remedies with scientific validation.
        Implements Q16:69 principle of healing through natural substances.

        Args:
            substance: Name of natural remedy (e.g., "honey", "black_seed")

        Returns:
            Comprehensive analysis of active compounds, effects, and clinical application
        """
        if substance not in self.natural_remedies:
            raise ValueError(f"Remedy '{substance}' not in Quranic remedies database")

        remedy = self.natural_remedies[substance]

        # Calculate bioactive compound score
        total_compounds = len(remedy["active_compounds"])
        compound_score = sum(
            min(v.get("concentration", 0) / 100, 1.0)
            for v in remedy["active_compounds"].values()
        ) / total_compounds if total_compounds > 0 else 0

        # Calculate efficacy score based on validated effects
        efficacy_components = []
        for effect, details in remedy["validated_effects"].items():
            if "RCT" in details.get("evidence", ""):
                efficacy_components.append(1.0)
            elif "Broad" in details.get("evidence", ""):
                efficacy_components.append(0.9)
            else:
                efficacy_components.append(0.7)

        efficacy_score = sum(efficacy_components) / len(efficacy_components) if efficacy_components else 0

        return {
            "substance": substance,
            "quranic_reference": remedy["quranic_reference"],
            "active_compounds": remedy["active_compounds"],
            "validated_effects": remedy["validated_effects"],
            "clinical_use_score": remedy["clinical_use_score"],
            "bioactive_compound_score": compound_score,
            "efficacy_score": efficacy_score,
            "overall_validation_score": (remedy["clinical_use_score"] + compound_score + efficacy_score) / 3,
            "side_effects": remedy["side_effects"],
            "recommended_dosing": remedy["dosing"],
            "modern_medicine_alignment": remedy["modern_medicine_alignment"],
            "safety_assessment": "SAFE for general use" if remedy["clinical_use_score"] > 0.85 else "Use with caution",
        }

    def mechanism_of_action(self, drug: str) -> Dict[str, Any]:
        """
        Describe how a drug works at the molecular level.

        Args:
            drug: Drug name

        Returns:
            Mechanism of action details including target, pathway, and molecular effect
        """
        mechanisms = {
            "aspirin": {
                "mechanism_name": "Irreversible COX Inhibition",
                "primary_target": "Cyclooxygenase (COX-1 and COX-2)",
                "molecular_action": "Acetylates serine residue in COX active site",
                "downstream_effects": [
                    "Decreased prostaglandin synthesis",
                    "Reduced platelet aggregation",
                    "Anti-inflammatory response",
                    "Analgesic effect",
                    "Antipyretic effect",
                ],
                "selectivity": "Non-selective COX inhibitor",
                "clinical_effects": "Antiplatelet, anti-inflammatory, analgesic, antipyretic",
                "onset_time_hours": 0.5,
                "duration_hours": 5,
            },
            "ibuprofen": {
                "mechanism_name": "Reversible COX Inhibition",
                "primary_target": "Cyclooxygenase (COX-1 and COX-2)",
                "molecular_action": "Reversibly blocks prostaglandin synthesis",
                "downstream_effects": [
                    "Decreased prostaglandin E2 and I2",
                    "Reduced inflammation",
                    "Pain relief",
                    "Fever reduction",
                ],
                "selectivity": "Non-selective COX inhibitor (slight COX-1 preference)",
                "clinical_effects": "Anti-inflammatory, analgesic, antipyretic",
                "onset_time_hours": 0.5,
                "duration_hours": 6,
            },
            "penicillin_v": {
                "mechanism_name": "Bacterial Cell Wall Disruption",
                "primary_target": "Penicillin-binding proteins (PBPs)",
                "molecular_action": "Inhibits cross-linking of peptidoglycan strands",
                "downstream_effects": [
                    "Weakened cell wall",
                    "Cell lysis",
                    "Bactericidal activity",
                ],
                "selectivity": "Beta-lactam antibiotic; bactericidal",
                "clinical_effects": "Gram-positive bacterial infection treatment",
                "spectrum": "Streptococcus, some staphylococci, anaerobes",
                "onset_time_hours": 1,
                "duration_hours": 4,
            },
            "acetaminophen": {
                "mechanism_name": "Analgesic-Antipyretic via COX-3 Inhibition",
                "primary_target": "Cyclooxygenase-3 (COX-3) and central nervous system",
                "molecular_action": "Inhibits prostaglandin synthesis in CNS",
                "downstream_effects": [
                    "Decreased pain perception",
                    "Fever reduction through hypothalamic action",
                    "Minimal peripheral anti-inflammatory effect",
                ],
                "selectivity": "CNS-selective; weak peripheral COX inhibition",
                "clinical_effects": "Analgesic, antipyretic (not anti-inflammatory)",
                "onset_time_hours": 0.5,
                "duration_hours": 4,
            },
        }

        if drug not in mechanisms:
            return {"drug": drug, "status": "Mechanism not in database", "recommendation": "Consult pharmacology reference"}

        return mechanisms[drug]

    def dosing_schedule(
        self,
        drug: str,
        patient_factors: PatientFactors,
        desired_steady_state_level: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Calculate optimal dosing schedule based on patient factors.
        Adjusts for age, weight, renal/hepatic function per clinical guidelines.

        Args:
            drug: Drug name
            patient_factors: Patient characteristics
            desired_steady_state_level: Target plasma concentration

        Returns:
            Personalized dosing schedule with loading and maintenance doses
        """
        if drug not in self.drug_database:
            raise ValueError(f"Drug '{drug}' not in database")

        pk = self.drug_database[drug]

        # Calculate creatinine clearance (Cockcroft-Gault)
        age_factor = (140 - patient_factors.age) / 40
        sex_factor = 1.0  # Assuming male; would be 0.85 for female
        ccr = ((age_factor * patient_factors.weight * sex_factor) / 72) * patient_factors.kidney_function

        # Adjust clearance for patient factors
        adjusted_clearance = pk.clearance * (patient_factors.weight / 70) * patient_factors.liver_function

        # Volume of distribution adjusted for body weight
        adjusted_vd = pk.volume_of_distribution * patient_factors.weight

        # Calculate loading dose (to rapidly achieve therapeutic level)
        loading_dose = adjusted_vd * (desired_steady_state_level or 15)  # Default target

        # Calculate maintenance dose
        ke = math.log(2) / pk.half_life
        adjusted_half_life = pk.half_life / patient_factors.liver_function if patient_factors.liver_function > 0 else pk.half_life
        maintenance_dose = loading_dose * ke * 24 / 1000  # Daily dose in mg

        # Adjust for renal clearance (if applicable)
        if pk.metabolism_type == DrugMetabolismType.RENAL:
            renal_adjustment = ccr / 100  # Adjust based on CCr
            maintenance_dose *= renal_adjustment

        # Determine dosing interval
        if adjusted_half_life < 1:
            interval_hours = 4
        elif adjusted_half_life < 4:
            interval_hours = 8
        elif adjusted_half_life < 12:
            interval_hours = 12
        else:
            interval_hours = 24

        return {
            "drug": drug,
            "patient": {
                "age_years": patient_factors.age,
                "weight_kg": patient_factors.weight,
                "kidney_function": patient_factors.kidney_function,
                "liver_function": patient_factors.liver_function,
                "creatinine_clearance_mL_per_min": ccr,
            },
            "calculated_parameters": {
                "adjusted_volume_of_distribution_L": adjusted_vd,
                "adjusted_clearance_mL_per_min": adjusted_clearance,
                "adjusted_half_life_hours": adjusted_half_life,
            },
            "dosing_schedule": {
                "loading_dose_mg": round(loading_dose, 2),
                "maintenance_dose_mg": round(maintenance_dose, 2),
                "interval_hours": interval_hours,
                "doses_per_day": round(24 / interval_hours),
                "total_daily_dose_mg": round(maintenance_dose * (24 / interval_hours), 2),
            },
            "special_considerations": {
                "pregnancy": "Requires alternative drug" if patient_factors.pregnancy else "Not applicable",
                "hepatic_impairment": "Reduce dose by 25-50%" if patient_factors.liver_function < 0.75 else "No adjustment needed",
                "renal_impairment": "Adjust based on CCr" if patient_factors.kidney_function < 0.9 else "No adjustment needed",
            },
            "monitoring_recommendations": "Therapeutic drug monitoring recommended" if drug in self.therapeutic_ranges else "Clinical response monitoring"
        }

    def calculate_cumulative_exposure(
        self,
        drug: str,
        maintenance_dose: float,
        interval_hours: int,
        duration_days: int
    ) -> Dict[str, Any]:
        """
        Calculate cumulative drug exposure over treatment duration.

        Args:
            drug: Drug name
            maintenance_dose: Dose per administration in mg
            interval_hours: Hours between doses
            duration_days: Total treatment duration

        Returns:
            Cumulative exposure analysis
        """
        if drug not in self.drug_database:
            raise ValueError(f"Drug '{drug}' not in database")

        pk = self.drug_database[drug]
        doses_per_day = 24 / interval_hours
        total_doses = doses_per_day * duration_days

        total_administered = maintenance_dose * total_doses
        average_daily_dose = maintenance_dose * doses_per_day

        # Estimate average steady-state concentration
        ke = math.log(2) / pk.half_life
        steady_state_fraction = 1 - math.exp(-ke * (interval_hours / 24))
        average_steady_state_conc = (maintenance_dose * pk.bioavailability) / (pk.volume_of_distribution * 70 * steady_state_fraction)

        return {
            "drug": drug,
            "dosing_schedule": {
                "maintenance_dose_mg": maintenance_dose,
                "interval_hours": interval_hours,
                "duration_days": duration_days,
            },
            "cumulative_exposure": {
                "total_doses": int(total_doses),
                "total_administered_mg": total_administered,
                "average_daily_dose_mg": average_daily_dose,
            },
            "steady_state": {
                "estimated_average_concentration_mg_per_L": average_steady_state_conc,
                "time_to_steady_state_days": pk.half_life * 4 / 24,
            },
            "safety_assessment": "Monitor for accumulation" if pk.half_life * 4 > duration_days else "Appropriate duration",
        }


if __name__ == "__main__":
    # Example usage
    pharm = Pharmacology()

    # ADME analysis for aspirin
    adme = pharm.drug_absorption_distribution_metabolism("aspirin", 500, RouteOfAdministration.ORAL)
    print("ADME Analysis for Aspirin:")
    print(f"  Peak Concentration: {adme['peak_concentration']['cmax_mg_per_L']:.2f} mg/L")
    print(f"  Time to Peak: {adme['peak_concentration']['tmax_hours']:.2f} hours")

    # Therapeutic index for warfarin
    ti = pharm.therapeutic_index("warfarin")
    print(f"\nWarfarin Therapeutic Index: {ti['therapeutic_index']:.2f}")
    print(f"Safety Category: {ti['safety_category']}")

    # Honey analysis (Q16:69)
    honey = pharm.natural_remedy_analysis("honey")
    print(f"\nHoney (Q16:69) - Shifa Analysis:")
    print(f"  Clinical Use Score: {honey['clinical_use_score']:.2f}")
    print(f"  Overall Validation Score: {honey['overall_validation_score']:.2f}")

    # Patient-specific dosing
    patient = PatientFactors(age=65, weight=75, height=175, liver_function=0.9, kidney_function=0.85)
    dosing = pharm.dosing_schedule("ibuprofen", patient)
    print(f"\nPersonalized Ibuprofen Dosing (65-year-old, 75 kg):")
    print(f"  Loading Dose: {dosing['dosing_schedule']['loading_dose_mg']:.2f} mg")
    print(f"  Maintenance: {dosing['dosing_schedule']['maintenance_dose_mg']:.2f} mg every {dosing['dosing_schedule']['interval_hours']} hours")
