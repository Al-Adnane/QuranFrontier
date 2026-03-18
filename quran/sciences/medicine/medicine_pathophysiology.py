"""
Pathophysiology Module for Quranic Medicine Applications
=========================================================
Implements disease mechanisms from the Quran:
- Q26:80: "And when I am ill, it is He who cures me" (Understanding illness)
- Q2:269: "He grants wisdom to whom He wills" (Scientific understanding of disease)
- Q9:14: Healing through intervention and understanding

Models disease pathogenesis, cellular injury responses, inflammatory cascades,
tissue repair and regeneration, and multi-system complications with scientific rigor.

Author: QuranFrontier AI System
License: Proprietary - QuranFrontier Project
"""

from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import math
from datetime import datetime, timedelta


class CellularInjuryType(Enum):
    """Types of cellular injury mechanisms."""
    ISCHEMIC = "ischemic"  # Lack of oxygen
    TOXIC = "toxic"  # Chemical poisoning
    THERMAL = "thermal"  # Heat or cold
    INFECTIOUS = "infectious"  # Microbial invasion
    IMMUNE = "immune"  # Autoimmune
    MECHANICAL = "mechanical"  # Trauma
    RADIATION = "radiation"


class CellularResponse(Enum):
    """Cellular responses to injury."""
    HYPERTROPHY = "hypertrophy"  # Increase in cell size
    HYPERPLASIA = "hyperplasia"  # Increase in cell number
    METAPLASIA = "metaplasia"  # Change of cell type
    DYSPLASIA = "dysplasia"  # Abnormal development
    APOPTOSIS = "apoptosis"  # Programmed cell death
    NECROSIS = "necrosis"  # Cell death from injury
    AUTOPHAGY = "autophagy"  # Self-digestion


class TissueType(Enum):
    """Types of tissue for repair analysis."""
    EPITHELIAL = "epithelial"
    CONNECTIVE = "connective"
    MUSCLE = "muscle"
    NEURAL = "neural"
    BONE = "bone"
    VASCULAR = "vascular"


@dataclass
class CellularCompartment:
    """Cellular structure with injury potential."""
    name: str
    percent_cell_volume: float
    function: str
    sensitivity_to_injury: float  # 0-1, higher = more sensitive


@dataclass
class DiseaseProgression:
    """Timeline of disease development."""
    stage: str
    days_elapsed: int
    clinical_features: List[str]
    biomarkers: Dict[str, float]
    severity: float  # 0-1


class Pathophysiology:
    """
    Pathophysiology class implementing disease mechanisms integrated with
    Quranic healing principles (Q26:80, Q2:269, Q9:14).
    """

    def __init__(self):
        """Initialize pathophysiology module with disease models."""
        self.cellular_injuries = self._initialize_cellular_injuries()
        self.disease_models = self._initialize_disease_models()
        self.inflammation_mediators = self._initialize_inflammation_mediators()
        self.tissue_repair_timelines = self._initialize_repair_timelines()
        self.cellular_compartments = self._initialize_cellular_compartments()

    def _initialize_cellular_injuries(self) -> Dict[str, Dict[str, Any]]:
        """Initialize cellular injury types and consequences."""
        return {
            "ischemic_injury": {
                "mechanism": "ATP depletion from lack of oxygen",
                "timeline_minutes": {
                    "0-2": "Aerobic metabolism fails; anaerobic metabolism begins",
                    "2-5": "ATP depleted; Na/K-ATPase fails; cell swells",
                    "5-10": "Membrane integrity lost; Ca2+ influx; enzyme activation",
                    ">10": "Irreversible injury; cell death (necrosis)",
                },
                "affected_organelles": ["Mitochondria", "Nucleus", "Endoplasmic reticulum"],
                "cellular_features": ["Cytoplasmic swelling", "Pyknosis", "Karyorrhexis"],
                "most_sensitive_organs": ["Brain", "Heart", "Kidney"],
                "recovery_if_reperfused": "Within 5 minutes"
            },
            "toxic_injury": {
                "mechanism": "Chemical or drug-induced cellular damage",
                "examples": ["Heavy metals", "Drugs", "Pesticides", "Industrial chemicals"],
                "target_molecules": ["Proteins", "DNA", "Cell membrane", "Mitochondria"],
                "cellular_response": "Apoptosis if low dose; necrosis if high dose",
                "dose_dependency": "Paracelsus principle - dose makes the poison",
                "timeline_hours_to_days": "Variable by toxin"
            },
            "thermal_injury": {
                "mechanism": "Heat or cold damages proteins and cell structure",
                "heat_effects": {
                    "42C": "Protein denaturation begins",
                    "45C": "Irreversible protein damage",
                    "60C": "Cell death from coagulation necrosis"
                },
                "cold_effects": {
                    "4C": "Decreased metabolism; reversible injury",
                    "-5C": "Ice crystal formation; cellular rupture",
                },
                "tissue_damage_severity": "Dependent on temperature and duration"
            },
            "infectious_injury": {
                "mechanism": "Microbial invasion and toxin production",
                "pathogen_strategies": ["Direct cell invasion", "Toxin production", "Immune evasion"],
                "cellular_response": "Apoptosis (immune trigger) or necrosis (severe infection)",
                "inflammatory_consequences": "Bystander cell damage from immune response"
            },
        }

    def _initialize_disease_models(self) -> Dict[str, Dict[str, Any]]:
        """Initialize pathophysiology models for common diseases."""
        return {
            "bacterial_pneumonia": {
                "pathogen": "Streptococcus pneumoniae, Haemophilus influenzae",
                "pathogenesis_stages": [
                    {"stage": 1, "day": 0, "description": "Colonization of respiratory epithelium", "location": "Upper airway"},
                    {"stage": 2, "day": 1, "description": "Aspiration and alveolar infection", "location": "Alveoli"},
                    {"stage": 3, "day": 2, "description": "Inflammatory exudate; consolidation", "location": "Lung parenchyma"},
                    {"stage": 4, "day": 3, "description": "Neutrophil infiltration; fibrin deposition", "location": "Alveolar space"},
                    {"stage": 5, "day": 7, "description": "Organization and resolution or progression", "location": "Affected lobe"},
                ],
                "affected_organs": ["Lungs", "Blood", "Heart (potential)"],
                "clinical_severity": "Mild to life-threatening",
                "untreated_mortality": 0.35,
                "with_treatment_mortality": 0.05,
                "treatment": "Antibiotics, supportive care"
            },
            "myocardial_infarction": {
                "cause": "Coronary artery thrombosis/stenosis",
                "pathogenesis_stages": [
                    {"stage": "Acute phase", "hours": "0-1", "process": "Ischemic cell death begins"},
                    {"stage": "Early necrotic phase", "hours": "1-6", "process": "Coagulation necrosis of myocytes"},
                    {"stage": "Late necrotic phase", "hours": "6-24", "process": "Neutrophilic infiltration"},
                    {"stage": "Organization", "days": "3-21", "process": "Fibroblast infiltration; collagen deposition"},
                    {"stage": "Remodeling", "weeks": "3-12", "process": "Scar maturation"},
                ],
                "affected_tissues": ["Myocardium", "Conducting system", "Valve apparatus"],
                "complications": ["Cardiogenic shock", "Ventricular rupture", "Arrhythmias"],
                "left_ventricular_ejection_fraction_impact": "Drops 5-20% per 10% infarcted muscle",
                "recovery_timeline": "Partial recovery over 3-6 months; permanent damage"
            },
            "type_2_diabetes_mellitus": {
                "pathogenesis": "Insulin resistance + relative insulin deficiency",
                "stages": [
                    {"stage": "Metabolic dysfunction", "years": "0-5", "features": ["Insulin resistance", "Normal glucose", "Hyperinsulinemia"]},
                    {"stage": "Impaired glucose tolerance", "years": "5-10", "features": ["Fasting glucose 100-125", "Postprandial >140"]},
                    {"stage": "Overt diabetes", "years": ">10", "features": ["Fasting glucose >126", "Symptoms"]},
                    {"stage": "Chronic complications", "years": ">15-20", "features": ["Retinopathy", "Nephropathy", "Neuropathy"]},
                ],
                "organ_involvement": ["Pancreas", "Liver", "Muscle", "Adipose", "Vasculature", "Kidneys", "Eyes", "Nerves"],
                "inflammatory_component": "Chronic low-grade inflammation",
                "reversibility": "Early stages reversible with lifestyle; later stages managed"
            },
            "acute_infection_syndrome": {
                "triggers": ["Bacterial", "Viral", "Fungal"],
                "systemic_response": ["Fever", "Leukocytosis", "CRP elevation", "Cytokine storm"],
                "timeline": {
                    "0-6 hours": "Initial pathogen invasion and replication",
                    "6-24 hours": "Innate immune activation; local inflammation",
                    "24-72 hours": "Peak inflammatory response; clinical manifestations",
                    "72 hours-7 days": "Resolution or progression to sepsis"
                },
                "progression_to_sepsis": {
                    "condition": "Uncontrolled systemic inflammation",
                    "mortality_sepsis": 0.25,
                    "mortality_septic_shock": 0.40
                }
            },
        }

    def _initialize_inflammation_mediators(self) -> Dict[str, Dict[str, Any]]:
        """Initialize inflammatory cascade mediators."""
        return {
            "il_6": {
                "source": "Macrophages, T-cells, endothelium",
                "role": "Acute phase response; fever; anti-inflammatory (context dependent)",
                "effects": [
                    "Hepatic acute phase protein synthesis",
                    "Fever induction (hypothalamic action)",
                    "Leukocyte recruitment",
                    "Vascular permeability increase"
                ],
                "normal_level": "<7 pg/mL",
                "elevation_indication": "Tissue injury, infection, inflammation"
            },
            "tnf_alpha": {
                "source": "Macrophages, lymphocytes",
                "role": "Initiates inflammatory cascade; septic shock mediator",
                "effects": [
                    "Vascular permeability increase",
                    "Leukocyte recruitment",
                    "Shock (in excess)",
                    "Apoptosis induction"
                ],
                "normal_level": "<5 pg/mL",
                "critical_level": ">50 pg/mL indicates severe systemic inflammation"
            },
            "il_10": {
                "source": "T-regulatory cells, macrophages",
                "role": "Anti-inflammatory; resolution of inflammation",
                "effects": [
                    "Suppresses pro-inflammatory cytokine production",
                    "Promotes tissue remodeling",
                    "Promotes wound healing"
                ],
                "normal_level": "1-10 pg/mL",
                "therapeutic_target": "Increase for resolution"
            },
            "prostaglandins": {
                "source": "All nucleated cells",
                "role": "Inflammation mediators; pain, vasodilation",
                "effects": [
                    "Vasodilation and increased vascular permeability",
                    "Pain induction",
                    "Fever induction",
                    "Platelet aggregation (PGE2 vs PGI2)"
                ],
                "targeted_by": "NSAIDs, aspirin"
            },
            "complement": {
                "source": "Liver, macrophages, endothelium",
                "role": "Cascading amplification of inflammation",
                "pathway": "Classical → C3 → C5 → MAC (membrane attack complex)",
                "effects": [
                    "Opsonization (tagging pathogens)",
                    "Direct pathogen killing",
                    "Leukocyte recruitment",
                    "Inflammation amplification"
                ]
            },
        }

    def _initialize_repair_timelines(self) -> Dict[str, Dict[str, Any]]:
        """Initialize tissue repair timelines."""
        return {
            "cutaneous_wound_healing": {
                "tissue": "Skin",
                "timeline": {
                    "0-30 min": "Hemostasis - platelet aggregation, clotting cascade",
                    "30 min-2 days": "Inflammation - neutrophil infiltration, cleanup",
                    "2-14 days": "Proliferation - fibroblast infiltration, collagen deposition, angiogenesis",
                    "14 days-2 years": "Remodeling - collagen cross-linking, tensile strength increase"
                },
                "healing_phases": ["Hemostasis", "Inflammation", "Proliferation", "Remodeling"],
                "factors_affecting_healing": [
                    "Age (slower in elderly)",
                    "Nutrition (especially protein, vitamin C, zinc)",
                    "Infection (delays healing significantly)",
                    "Vascular status (must have blood flow)",
                    "Psychological stress (impairs healing)"
                ],
                "collagen_timeline": {
                    "1 week": "10% of final strength",
                    "2 weeks": "20% of final strength",
                    "4 weeks": "50% of final strength",
                    "8 weeks": "70% of final strength",
                    "1 year": "95% of final strength"
                }
            },
            "bone_fracture_healing": {
                "tissue": "Bone",
                "timeline": {
                    "0-3 hours": "Inflammatory response; hematoma formation",
                    "0-1 week": "Inflammatory phase; damaged tissue removal",
                    "1-2 weeks": "Soft callus formation (cartilage)",
                    "2-8 weeks": "Hard callus formation (woven bone)",
                    "8-16 weeks": "Remodeling to mature bone",
                    "6-12 months": "Complete remodeling and restoration of biomechanical properties"
                },
                "healing_phases": ["Hematoma", "Soft callus", "Hard callus", "Remodeling"],
                "factors_affecting_healing": [
                    "Fracture alignment and immobility",
                    "Blood supply",
                    "Age (slower in elderly)",
                    "Infection (can lead to nonunion)",
                    "Nutrition"
                ],
                "biomechanical_strength_recovery": {
                    "4 weeks": 0.30,
                    "8 weeks": 0.60,
                    "12 weeks": 0.80,
                    "24 weeks": 0.95
                }
            },
            "myocardial_scar_formation": {
                "tissue": "Heart muscle",
                "timeline": {
                    "0-1 day": "Coagulation necrosis; minimal inflammation",
                    "1-3 days": "Neutrophil infiltration; inflammation peak",
                    "3-14 days": "Macrophage infiltration; fibroblast migration; early fibrosis",
                    "2-8 weeks": "Collagen deposition; scar maturation",
                    "2-12 months": "Scar remodeling; wall thinning possible"
                },
                "functional_consequences": {
                    "acute_phase": "Ventricular dysfunction; cardiogenic shock risk",
                    "chronic_phase": "Permanent loss of contractility; heart failure"
                },
                "scar_strength": {
                    "2 weeks": "Fragile; high rupture risk",
                    "4 weeks": "Moderate strength; rupture risk decreasing",
                    "8 weeks": "Near final strength; safe mobilization",
                    "12 weeks": "Final strength established"
                }
            },
            "neural_repair": {
                "tissue": "Peripheral and central nervous system",
                "peripheral_nerve": {
                    "timeline_weeks": "4-52 (highly variable)",
                    "rate": "1 mm/day regeneration",
                    "maximum_distance": "Can regenerate >1 meter",
                    "factors": "Proximity of cut, nerve cross-section size"
                },
                "central_nervous_system": {
                    "timeline": "Very limited; mostly permanent",
                    "neuroplasticity": "Some functional recovery through reorganization",
                    "rehabilitation": "Critical for maximizing remaining function"
                }
            },
        }

    def _initialize_cellular_compartments(self) -> List[CellularCompartment]:
        """Initialize cellular compartments with injury sensitivity."""
        return [
            CellularCompartment("Mitochondria", 0.2, "ATP production", 0.9),
            CellularCompartment("Nucleus", 0.1, "Gene expression", 0.7),
            CellularCompartment("Endoplasmic reticulum", 0.5, "Protein synthesis", 0.8),
            CellularCompartment("Golgi apparatus", 0.1, "Protein processing", 0.6),
            CellularCompartment("Lysosomes", 0.05, "Digestion", 0.9),
            CellularCompartment("Cell membrane", 0.05, "Protection/transport", 0.95),
        ]

    def disease_pathogenesis(self, disease_name: str) -> Dict[str, Any]:
        """
        Describe how a disease develops from cellular to systemic level.

        Args:
            disease_name: Name of disease

        Returns:
            Detailed pathogenesis explanation with timeline and mechanisms
        """
        if disease_name not in self.disease_models:
            return {"status": "Disease model not in database"}

        model = self.disease_models[disease_name]

        return {
            "disease": disease_name,
            "primary_cause": model.get("pathogen") or model.get("cause") or model.get("pathogenesis"),
            "pathogenesis_stages": model.get("pathogenesis_stages", []),
            "affected_organs": model.get("affected_organs") or model.get("affected_tissues", []),
            "clinical_severity": model.get("clinical_severity", "Variable"),
            "complications": model.get("complications", []),
            "treatment_impact": {
                "untreated_mortality": model.get("untreated_mortality"),
                "with_treatment_mortality": model.get("with_treatment_mortality") or model.get("mortality_sepsis"),
            },
            "recovery_timeline": model.get("recovery_timeline") or model.get("timeline", {}),
            "permanent_sequelae": "Depends on severity and timing of treatment",
            "quranic_principle": "Q26:80 - Understanding illness is first step to cure"
        }

    def cellular_injury_response(
        self,
        injury_type: CellularInjuryType,
        severity: float = 1.0
    ) -> Dict[str, Any]:
        """
        Model cellular response to injury.

        Args:
            injury_type: Type of cellular injury
            severity: Severity factor (0-2, where 1.0 is moderate)

        Returns:
            Cellular response profile
        """
        if injury_type.value not in self.cellular_injuries:
            return {"status": "Injury type not in database"}

        injury_data = self.cellular_injuries[injury_type.value]

        # Determine cellular response based on severity
        if severity < 0.5:
            cellular_response = CellularResponse.AUTOPHAGY
            recovery = "Complete recovery likely"
        elif severity < 1.5:
            cellular_response = CellularResponse.APOPTOSIS
            recovery = "Tissue remodeling; cell replacement"
        else:
            cellular_response = CellularResponse.NECROSIS
            recovery = "Permanent tissue loss; scar formation"

        return {
            "injury_type": injury_type.value,
            "severity_factor": severity,
            "mechanism": injury_data.get("mechanism", ""),
            "timeline": injury_data.get("timeline_minutes") or injury_data.get("timeline_hours_to_days", {}),
            "affected_organelles": injury_data.get("affected_organelles", []),
            "cellular_features": injury_data.get("cellular_features", []),
            "primary_cellular_response": cellular_response.value,
            "expected_recovery": recovery,
            "most_vulnerable_organs": injury_data.get("most_sensitive_organs", []),
            "critical_intervention_window": "Minutes to hours depending on injury type",
            "quranic_understanding": "Q26:80 - Recognition of illness and seeking cure is central to Islamic teaching"
        }

    def inflammation_cascade(self, trigger: str) -> Dict[str, Any]:
        """
        Model inflammatory cascade triggered by injury or pathogen.

        Args:
            trigger: Type of trigger (infection, trauma, autoimmune)

        Returns:
            Inflammatory cascade timeline with mediator activation
        """
        cascade_profiles = {
            "bacterial_infection": {
                "initial_recognition": "TLR4 (lipopolysaccharide recognition)",
                "cascade_sequence": [
                    "1. TNF-α and IL-1 production by macrophages",
                    "2. Chemokine production (IL-8, MCP-1)",
                    "3. Leukocyte recruitment from blood",
                    "4. Complement activation (classical and alternative)",
                    "5. Prostaglandin and leukotriene production",
                    "6. Adhesion molecule upregulation",
                    "7. IL-6, IL-10 production (systemic response)"
                ],
                "timeline_hours": {
                    "0-1": "Pattern recognition; first cytokine release",
                    "1-4": "Cascade amplification; leukocyte recruitment begins",
                    "4-12": "Peak inflammatory response; tissue damage possible",
                    "12-24": "Resolution phase if infection controlled"
                },
                "mediators_involved": ["TNF-α", "IL-1", "IL-6", "IL-8", "Complement", "Prostaglandins"],
                "tissue_damage_mechanism": "Bystander damage from immune effectors",
            },
            "trauma": {
                "initial_trigger": "Danger-associated molecular patterns (DAMPs)",
                "cascade_sequence": [
                    "1. Platelets aggregate and release granule contents",
                    "2. Complement activation (alternative pathway)",
                    "3. Tissue macrophages produce TNF-α and IL-1",
                    "4. Neutrophil recruitment",
                    "5. Vascular permeability increases",
                    "6. Edema formation",
                    "7. Pro-resolution signals (IL-10, TGF-β)"
                ],
                "timeline_minutes_to_hours": {
                    "0-5 min": "Hemostasis and initial inflammation",
                    "5 min-2 hours": "Early inflammatory cell recruitment",
                    "2-24 hours": "Peak inflammatory response",
                    "24-72 hours": "Resolution phase; fibroblast infiltration"
                },
                "tissue_damage": "Mechanical + inflammatory",
            },
            "autoimmune": {
                "pathology": "Self-directed immune response against host antigens",
                "cascade_sequence": [
                    "1. Autoreactive T-cell activation",
                    "2. Autoreactive B-cell activation and antibody production",
                    "3. Immune complex formation and deposition",
                    "4. Complement activation at tissue sites",
                    "5. Tissue-resident immune cell activation",
                    "6. Chronic inflammatory infiltrate",
                    "7. Progressive tissue destruction"
                ],
                "timeline_days_to_weeks": {
                    "0-7 days": "Initial activation; minimal tissue changes",
                    "1-4 weeks": "Tissue infiltration; beginning of damage",
                    "4-12 weeks": "Chronic inflammation; significant tissue remodeling",
                    ">12 weeks": "Chronic disease; potential organ dysfunction"
                },
                "tissue_damage": "Chronic; progressive; organ-dependent"
            },
        }

        if trigger not in cascade_profiles:
            cascade = cascade_profiles["bacterial_infection"]  # Default
        else:
            cascade = cascade_profiles[trigger]

        return {
            "inflammatory_trigger": trigger,
            "initial_recognition_mechanism": cascade.get("initial_recognition") or cascade.get("initial_trigger"),
            "cascade_sequence": cascade.get("cascade_sequence", []),
            "timeline": cascade.get("timeline_hours") or cascade.get("timeline_minutes_to_hours") or cascade.get("timeline_days_to_weeks", {}),
            "key_mediators": cascade.get("mediators_involved", ["TNF-α", "IL-1", "IL-6", "IL-8"]),
            "tissue_damage_mechanism": cascade.get("tissue_damage_mechanism") or cascade.get("tissue_damage"),
            "resolution_factors": ["Pathogen elimination", "Anti-inflammatory cytokine production", "Regulatory T-cell activation"],
            "failure_to_resolve": "Leads to chronic inflammation and tissue remodeling"
        }

    def tissue_repair_regeneration(
        self,
        tissue_type: TissueType,
        injury_extent: float = 0.5
    ) -> Dict[str, Any]:
        """
        Model tissue repair and regeneration capabilities.

        Args:
            tissue_type: Type of tissue
            injury_extent: Extent of injury (0-1, where 1.0 is complete destruction)

        Returns:
            Repair timeline and functional recovery profile
        """
        tissue_key = tissue_type.value
        repair_data = self.tissue_repair_timelines.get("cutaneous_wound_healing")  # Default

        # Select specific repair timeline
        if "cutaneous" in tissue_key or tissue_key == "epithelial":
            repair_data = self.tissue_repair_timelines["cutaneous_wound_healing"]
        elif "bone" in tissue_key or tissue_key == "bone":
            repair_data = self.tissue_repair_timelines["bone_fracture_healing"]
        elif "muscle" in tissue_key or tissue_key == "muscle":
            repair_data = self.tissue_repair_timelines["cutaneous_wound_healing"]  # Similar timeline
        elif "neural" in tissue_key or tissue_key == "neural":
            repair_data = self.tissue_repair_timelines["neural_repair"]

        # Calculate repair timeline based on injury extent
        repair_multiplier = 1 + (injury_extent * 1.5)  # 1-2.5x normal time

        # Functional recovery rate
        recovery_rate = (1 - injury_extent) * 100  # Potential recovery percentage

        return {
            "tissue_type": tissue_type.value,
            "injury_extent_percent": injury_extent * 100,
            "repair_potential": recovery_rate,
            "repair_timeline": repair_data.get("timeline", {}),
            "repair_phases": repair_data.get("healing_phases") or repair_data.get("timeline_weeks"),
            "factors_affecting_repair": repair_data.get("factors_affecting_healing", []),
            "functional_recovery": {
                "rapid_phase_weeks": round(2 * repair_multiplier),
                "plateau_phase_months": round(3 * repair_multiplier),
                "maximum_recovery_percent": recovery_rate
            },
            "scar_formation_likelihood": "High" if injury_extent > 0.7 else "Moderate" if injury_extent > 0.4 else "Low",
            "rehabilitation_importance": "Critical for optimizing functional recovery",
            "neuroplasticity_potential": "Significant in neural tissue; moderate in other tissues"
        }

    def systems_involvement(self, disease: str) -> Dict[str, Any]:
        """
        Analyze multi-organ/multi-system involvement in disease.

        Args:
            disease: Disease name

        Returns:
            System-by-system pathophysiological analysis
        """
        if disease not in self.disease_models:
            return {"status": "Disease not in database"}

        model = self.disease_models[disease]

        # Common system involvement patterns
        system_manifestations = {
            "cardiovascular": {
                "mechanisms": ["Inflammation", "Microthrombi", "Direct infection"],
                "manifestations": ["Hypotension", "Arrhythmias", "Myocarditis"]
            },
            "respiratory": {
                "mechanisms": ["Inflammatory edema", "Ventilation-perfusion mismatch"],
                "manifestations": ["Dyspnea", "Hypoxemia", "ARDS"]
            },
            "renal": {
                "mechanisms": ["Acute tubular necrosis", "Sepsis-related", "Shock"],
                "manifestations": ["Oliguria", "Elevated creatinine", "Proteinuria"]
            },
            "hepatic": {
                "mechanisms": ["Inflammatory infiltration", "Ischemia"],
                "manifestations": ["Elevated transaminases", "Altered synthetic function"]
            },
            "hematologic": {
                "mechanisms": ["DIC", "Hemolysis", "Immune activation"],
                "manifestations": ["Thrombocytopenia", "Anemia", "Coagulopathy"]
            },
            "neurologic": {
                "mechanisms": ["Encephalopathy", "Cerebral edema", "Metabolic"],
                "manifestations": ["Confusion", "Seizures", "Coma"]
            },
        }

        affected_systems = model.get("affected_organs", [])
        system_analysis = {}

        for system_name, system_detail in system_manifestations.items():
            system_analysis[system_name] = {
                "affected": any(organ in str(system_name) for organ in affected_systems),
                "mechanisms": system_detail.get("mechanisms", []),
                "clinical_manifestations": system_detail.get("manifestations", [])
            }

        return {
            "disease": disease,
            "primary_affected_systems": affected_systems,
            "system_by_system_analysis": system_analysis,
            "cascade_pattern": "One system failure can precipitate others",
            "mortality_risk": "Multi-system involvement increases mortality significantly",
            "critical_organ_monitoring": "Continuous assessment of vital organs during acute phase",
            "quranic_wisdom": "Q2:269 - Allah grants understanding of disease mechanisms to enable healing"
        }

    def organ_dysfunction_severity(
        self,
        disease: str,
        days_elapsed: int
    ) -> Dict[str, Any]:
        """
        Calculate organ dysfunction severity over disease course.

        Args:
            disease: Disease name
            days_elapsed: Days since disease onset

        Returns:
            Organ dysfunction score and severity assessment
        """
        if disease not in self.disease_models:
            return {"status": "Disease not in database"}

        model = self.disease_models[disease]

        # Simple progression model: severity increases then plateaus or decreases
        days_to_peak = 5
        recovery_rate = 0.05 if "infection" in disease.lower() else 0.02

        # Sigmoid progression
        if days_elapsed < days_to_peak:
            severity = min(1.0, (days_elapsed / days_to_peak) ** 1.5)
        else:
            severity = max(0.2, 1.0 - ((days_elapsed - days_to_peak) * recovery_rate))

        # Severity classification
        if severity < 0.3:
            severity_class = "MILD"
            prognosis = "Good with treatment"
        elif severity < 0.6:
            severity_class = "MODERATE"
            prognosis = "Guarded; requires intensive management"
        else:
            severity_class = "SEVERE"
            prognosis = "Guarded to poor; high mortality risk"

        return {
            "disease": disease,
            "days_elapsed": days_elapsed,
            "estimated_severity_score": round(severity, 2),
            "severity_classification": severity_class,
            "prognosis": prognosis,
            "expected_organ_involvement": model.get("affected_organs", []),
            "expected_complications": model.get("complications", []),
            "critical_interventions": "Supportive care, antibiotics, organ support as needed",
            "trajectory": "Peak severity around day 5-7; recovery over weeks to months if favorable"
        }


if __name__ == "__main__":
    # Example usage
    patho = Pathophysiology()

    # Disease pathogenesis
    pneumonia = patho.disease_pathogenesis("bacterial_pneumonia")
    print("Bacterial Pneumonia Pathogenesis:")
    print(f"  Stages: {len(pneumonia['pathogenesis_stages'])}")
    print(f"  Mortality without treatment: {pneumonia['treatment_impact']['untreated_mortality']*100:.0f}%")

    # Cellular injury response
    injury = patho.cellular_injury_response(CellularInjuryType.ISCHEMIC, severity=1.5)
    print(f"\nIschemic Injury Response (Severe):")
    print(f"  Primary cellular response: {injury['primary_cellular_response']}")
    print(f"  Recovery: {injury['expected_recovery']}")

    # Inflammation cascade
    cascade = patho.inflammation_cascade("bacterial_infection")
    print(f"\nInflammatory Cascade (Infection):")
    print(f"  Cascade steps: {len(cascade['cascade_sequence'])}")
    print(f"  Key mediators: {cascade['key_mediators']}")

    # Tissue repair
    wound = patho.tissue_repair_regeneration(TissueType.EPITHELIAL, injury_extent=0.4)
    print(f"\nWound Healing (40% injury):")
    print(f"  Repair potential: {wound['repair_potential']:.0f}%")
    print(f"  Scar formation: {wound['scar_formation_likelihood']}")
