"""
Mental Health Module for Quranic Medicine Applications
=======================================================
Implements psychological healing from the Quran:
- Q2:10: "In their hearts is a disease (of doubt and hypocrisy)"
- Q5:41: "Those in whose hearts is a disease"
- Q9:14: "He will heal the breasts of the people who believe"
- Q94:5-6: "So surely with hardship comes ease, surely with hardship comes ease"

Models psychological disorder mechanisms, neurotransmitter dysfunction, cognitive
frameworks, trauma responses, and integrates spiritual healing practices with
clinical psychology and psychopharmacology.

Author: QuranFrontier AI System
License: Proprietary - QuranFrontier Project
"""

from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import math
from datetime import datetime, timedelta


class PsychologicalDisorder(Enum):
    """Classification of psychological disorders."""
    MAJOR_DEPRESSION = "major_depression"
    ANXIETY_DISORDER = "anxiety_disorder"
    PANIC_DISORDER = "panic_disorder"
    PTSD = "post_traumatic_stress_disorder"
    OCD = "obsessive_compulsive_disorder"
    BIPOLAR_DISORDER = "bipolar_disorder"
    PSYCHOSIS = "psychosis"


class NeurotransmitterType(Enum):
    """Major neurotransmitter systems."""
    SEROTONIN = "serotonin"
    DOPAMINE = "dopamine"
    NOREPINEPHRINE = "norepinephrine"
    GABA = "gaba"
    GLUTAMATE = "glutamate"


class CognitiveBias(Enum):
    """Common cognitive distortions."""
    CATASTROPHIZING = "catastrophizing"
    OVERGENERALIZATION = "overgeneralization"
    PERSONALIZATION = "personalization"
    FILTERING = "filtering"
    MIND_READING = "mind_reading"


@dataclass
class NeurotransmitterProfile:
    """Neurotransmitter system status."""
    serotonin_level: float  # ng/mL (normal: 101-283)
    dopamine_level: float  # ng/mL
    norepinephrine_level: float  # ng/mL
    gaba_level: float  # nmol/L
    glutamate_level: float  # nmol/L


@dataclass
class StressResponse:
    """Acute stress response parameters."""
    cortisol_level: float  # nmol/L
    adrenaline_level: float  # nmol/L
    heart_rate: int  # bpm
    breathing_rate: int  # breaths/min
    blood_pressure_systolic: int  # mmHg
    blood_pressure_diastolic: int  # mmHg


@dataclass
class TraumaMemory:
    """Characteristics of traumatic memory."""
    event_type: str
    years_since_event: float
    intrusion_frequency_per_week: int
    avoidance_behaviors: int  # Count of avoidant behaviors
    emotional_intensity: float  # 0-10 scale
    dissociation_episodes_per_week: int


class MentalHealthModel:
    """
    Mental Health Model class implementing psychological healing integrated with
    Quranic principles (Q2:10, Q5:41, Q9:14, Q94:5-6).
    """

    def __init__(self):
        """Initialize mental health module with disorder models."""
        self.disorder_profiles = self._initialize_disorder_profiles()
        self.neurotransmitter_roles = self._initialize_neurotransmitter_roles()
        self.cognitive_distortions = self._initialize_cognitive_distortions()
        self.healing_modalities = self._initialize_healing_modalities()

    def _initialize_disorder_profiles(self) -> Dict[str, Dict[str, Any]]:
        """Initialize psychological disorder profiles."""
        return {
            "major_depression": {
                "quranic_reference": "Q2:10, Q5:41 - Disease in the heart",
                "neurobiological_basis": "Serotonin, dopamine, norepinephrine dysfunction",
                "dsm_criteria": {
                    "depressed_mood": "Most days, most of the day",
                    "anhedonia": "Loss of interest/pleasure in activities",
                    "sleep_disturbance": "Insomnia or hypersomnia",
                    "guilt": "Excessive or inappropriate guilt",
                    "concentration": "Reduced ability to concentrate",
                    "appetite": "Significant change in appetite",
                    "fatigue": "Persistent fatigue or loss of energy",
                    "psychomotor": "Observable agitation or retardation",
                    "suicidal_ideation": "Recurrent thoughts of death or suicide"
                },
                "duration_required": "2+ weeks with 5+ symptoms",
                "prevalence": 0.07,  # 7% lifetime prevalence
                "heritability": 0.37,  # 37% genetic contribution
                "neurotransmitter_abnormalities": {
                    "serotonin": "Decreased synthesis and receptor availability",
                    "dopamine": "Decreased in reward pathways",
                    "norepinephrine": "Decreased in arousal systems"
                },
                "brain_region_involvement": ["Prefrontal cortex", "Amygdala", "Hippocampus", "Anterior cingulate"],
                "untreated_mortality": 0.04,  # Suicide risk
            },
            "anxiety_disorder": {
                "quranic_reference": "Q94:5-6 - With difficulty comes ease (reassurance against anxiety)",
                "neurobiological_basis": "GABA, glutamate imbalance; amygdala hyperactivity",
                "subtypes": [
                    "Generalized anxiety disorder (worry about multiple domains)",
                    "Social anxiety disorder (fear of social judgment)",
                    "Specific phobia (fear of particular stimulus)"
                ],
                "symptoms": [
                    "Excessive worry on multiple days/weeks",
                    "Physical symptoms: tremor, sweating, palpitations",
                    "Sleep disturbance",
                    "Concentration difficulty",
                    "Restlessness or fatigue",
                    "Muscle tension"
                ],
                "prevalence": 0.10,  # 10% annual prevalence
                "neurotransmitter_abnormalities": {
                    "gaba": "Decreased inhibitory tone",
                    "glutamate": "Excessive excitation",
                    "serotonin": "Modulating role"
                },
                "amygdala_dysfunction": "Hyperactive fear response",
                "response_to_treatment": "Good; 60-70% response to SSRIs or CBT",
            },
            "post_traumatic_stress_disorder": {
                "quranic_reference": "Q2:214 - Testing with hardship; Q94:5-6 - Ease follows difficulty",
                "trigger": "Exposure to actual or threatened death, serious injury, or sexual violence",
                "core_symptoms": [
                    "Re-experiencing (intrusive memories, nightmares, flashbacks)",
                    "Avoidance (of trauma reminders)",
                    "Negative mood/cognition changes",
                    "Hyperarousal (hypervigilance, exaggerated startle response)"
                ],
                "timeline": "Symptoms present >1 month; acute (<3 months) or chronic (>3 months)",
                "prevalence": 0.04,  # 4% lifetime prevalence
                "genetic_vulnerability": 0.30,  # 30% heritable
                "brain_changes": {
                    "amygdala": "Hyperactive; enhanced threat detection",
                    "prefrontal_cortex": "Hypoactive; impaired emotion regulation",
                    "hippocampus": "Smaller volume; memory integration impaired"
                },
                "neurotransmitter_dysfunction": [
                    "Norepinephrine excess (hyperarousal)",
                    "Serotonin deficit (mood/anxiety)",
                    "GABA deficit (reduced inhibition)"
                ],
                "comorbidity_rate": 0.80,  # 80% have other disorders
            },
        }

    def _initialize_neurotransmitter_roles(self) -> Dict[str, Dict[str, Any]]:
        """Initialize neurotransmitter biochemical roles."""
        return {
            "serotonin": {
                "synthesis": "L-tryptophan → 5-hydroxytryptophan (5-HTP) → Serotonin",
                "synthesis_location": "Primarily in brainstem raphe nuclei; also in GI tract",
                "major_functions": [
                    "Mood regulation - elevated mood, contentment",
                    "Anxiety control - anxiolytic effects",
                    "Sleep regulation - promotes sleep",
                    "Appetite control",
                    "Pain modulation",
                    "Sexual function"
                ],
                "receptor_subtypes": "7 main types (5-HT1 through 5-HT7)",
                "therapeutic_target": "Selective serotonin reuptake inhibitors (SSRIs)",
                "deficiency_symptoms": ["Depression", "Anxiety", "Insomnia", "Appetite loss"],
                "normal_serum_level": "101-283 ng/mL",
                "dietary_sources": ["Tryptophan-rich foods", "Carbohydrates (enhance tryptophan uptake)"]
            },
            "dopamine": {
                "synthesis": "L-tyrosine → L-DOPA → Dopamine",
                "synthesis_location": "Substantia nigra, ventral tegmental area, hypothalamus",
                "major_functions": [
                    "Reward and motivation - pleasure, incentive salience",
                    "Movement control - motor execution",
                    "Attention and focus",
                    "Executive function and planning",
                    "Psychosis regulation - excess implicated in psychosis",
                    "Lactation inhibition"
                ],
                "pathway_involvement": [
                    "Mesolimbic pathway - reward and motivation",
                    "Mesocortical pathway - cognition and emotion",
                    "Nigrostriatal pathway - motor control",
                    "Tuberoinfundibular pathway - hormone regulation"
                ],
                "therapeutic_target": "Dopamine agonists or antagonists depending on disorder",
                "deficiency_symptoms": ["Anhedonia (loss of pleasure)", "Apathy", "Movement disorder"],
                "excess_symptoms": ["Psychosis", "Stereotypies"],
                "quranic_connection": "Reward and positive intention (niyyah) engagement"
            },
            "norepinephrine": {
                "synthesis": "Dopamine → Norepinephrine",
                "synthesis_location": "Locus coeruleus (brainstem); hypothalamus",
                "major_functions": [
                    "Arousal and alertness - wakefulness",
                    "Attention and focus - orienting response",
                    "Stress response - part of fight-or-flight",
                    "Blood pressure and heart rate regulation",
                    "Pain modulation",
                    "Memory consolidation"
                ],
                "locus_coeruleus_role": "Controls arousal tone across brain",
                "stress_response": "Massively increases in acute stress; dysregulated in chronic stress",
                "therapeutic_target": "SNRIs (serotonin-norepinephrine reuptake inhibitors)",
                "deficiency_symptoms": ["Low energy", "Poor attention", "Low motivation"],
                "excess_symptoms": ["Anxiety", "Hypervigilance", "Tremor", "Elevated BP"]
            },
            "gaba": {
                "role": "Primary inhibitory neurotransmitter",
                "synthesis": "Glutamate → GABA (via glutamate decarboxylase)",
                "major_functions": [
                    "Anxiety reduction - inhibitory tone",
                    "Seizure prevention - stabilizes neuronal firing",
                    "Muscle relaxation",
                    "Sleep promotion",
                    "Stress response modulation"
                ],
                "receptor_types": "GABA-A (ionotropic, fast) and GABA-B (metabotropic, slow)",
                "therapeutic_drugs": ["Benzodiazepines (GABA-A agonists)", "Barbiturates"],
                "natural_enhancement": "Yoga, meditation, physical exercise",
                "deficiency_effects": ["Anxiety", "Insomnia", "Seizures"],
                "balance_with_glutamate": "Critical for neuronal stability"
            },
            "glutamate": {
                "role": "Primary excitatory neurotransmitter",
                "balance_imperative": "Must be balanced with GABA for neuronal health",
                "functions": [
                    "Learning and memory - synaptic plasticity",
                    "Neural development",
                    "Synaptic strength regulation"
                ],
                "excitotoxicity": "Excess glutamate causes neuronal death",
                "implicated_in": ["PTSD (elevated)", "Anxiety (elevated)", "Depression (altered)"],
                "therapeutic_targets": ["NMDA antagonists", "MGlu modulators"],
                "gaba_glutamate_balance": "GABA:Glutamate ratio critical for mental health"
            },
        }

    def _initialize_cognitive_distortions(self) -> Dict[str, Dict[str, Any]]:
        """Initialize cognitive distortion patterns."""
        return {
            "catastrophizing": {
                "definition": "Assuming the worst possible outcome will occur",
                "example": "I made a small mistake at work → I will be fired → I will lose my house",
                "emotional_consequence": "Intense anxiety and dread",
                "prevalence_in_anxiety": 0.85,  # 85% of anxiety patients exhibit
                "cognitive_therapy_target": "Reality testing; probability assessment",
                "quranic_antidote": "Q65:7 - 'Allah will provide ease for all'"
            },
            "overgeneralization": {
                "definition": "One negative event treated as global pattern",
                "example": "One rejection → 'Nobody will ever like me'",
                "emotional_consequence": "Hopelessness; depression",
                "cognitive_pattern": "Use of absolute terms (always, never, everyone)",
                "cognitive_therapy_target": "Evidence-based thinking; gray-area awareness",
                "quranic_antidote": "Q3:139 - 'Do not weaken in resolve; you will overcome'"
            },
            "personalization": {
                "definition": "Taking responsibility for events outside one's control",
                "example": "Friend is sad → It's because of something I did",
                "emotional_consequence": "Guilt and shame",
                "underlying_belief": "I am responsible for others' emotions/outcomes",
                "cognitive_therapy_target": "Locus of control assessment",
                "quranic_antidote": "Q3:165 - 'That which has befallen you was ordained by Allah'"
            },
            "mind_reading": {
                "definition": "Assuming you know what others are thinking (negatively)",
                "example": "They looked at me funny → They think I'm stupid",
                "emotional_consequence": "Social anxiety; withdrawal",
                "cognitive_pattern": "Assumes others are judging negatively",
                "cognitive_therapy_target": "Testing assumptions; reality checking",
                "quranic_antidote": "Q49:12 - 'Avoid much assumptions; assumption is sin'"
            },
            "filtering": {
                "definition": "Focusing only on negative aspects while filtering out positive",
                "example": "Got 95% on test but focuses on the 5% missed",
                "emotional_consequence": "Persistent dissatisfaction; low self-worth",
                "information_processing": "Selective attention to threat/failure",
                "cognitive_therapy_target": "Attention retraining; balanced thinking",
                "quranic_antidote": "Q14:34 - 'If you count the blessings of Allah, you cannot enumerate them'"
            },
        }

    def _initialize_healing_modalities(self) -> Dict[str, Dict[str, Any]]:
        """Initialize psychological healing modalities with efficacy data."""
        return {
            "cognitive_behavioral_therapy": {
                "abbreviation": "CBT",
                "mechanism": "Identify and modify dysfunctional thoughts and behaviors",
                "sessions_recommended": 12-20,
                "efficacy_rate": 0.60,  # 60% response rate
                "gold_standard_for": ["Anxiety disorders", "Depression", "OCD", "PTSD"],
                "homework_requirement": "Essential; behavioral experiments and thought records",
                "quranic_parallel": "Modification of spiritual state (tazkiyah) through deliberate practice"
            },
            "mindfulness_meditation": {
                "mechanism": "Present-moment awareness without judgment",
                "practice_duration": "Daily, 10-30 minutes",
                "quranic_basis": "Q50:16 - 'We are nearer to man than his jugular vein'; constant awareness of Divine presence",
                "benefits": [
                    "Reduced anxiety and rumination",
                    "Improved emotional regulation",
                    "Enhanced prefrontal cortex activation",
                    "Decreased amygdala reactivity",
                    "Improved attention and focus"
                ],
                "brain_changes": "Increased gray matter density in prefrontal cortex and hippocampus",
                "efficacy_rate": 0.50,  # 50% response rate
                "time_to_benefit": "8-12 weeks of consistent practice"
            },
            "quranic_recitation_therapy": {
                "mechanism": "Rhythmic recitation with contemplation; Q9:14 principle - healing breasts of believers",
                "quranic_reference": "Q10:57 - 'O mankind, there has come to you an exhortation from your Lord and a healing for what is in the breasts'",
                "practice": "Daily recitation (Tilawah) with Tajweed (proper pronunciation)",
                "psychological_effects": [
                    "Activation of prefrontal cortex (meaning-making)",
                    "Soothing amygdala (emotional regulation)",
                    "Increased sense of purpose and meaning",
                    "Enhanced social connection (congregational recitation)"
                ],
                "brain_activity": "Similar to meditation; enhanced connectivity between regions",
                "cultural_relevance": "Traditional Islamic healing practice",
                "efficacy_integration": "Complementary to modern therapy"
            },
            "psychopharmacology": {
                "mechanism": "Medication to restore neurotransmitter balance",
                "ssri_class": {
                    "drugs": ["Sertraline", "Paroxetine", "Fluoxetine", "Citalopram"],
                    "target": "Serotonin reuptake inhibition",
                    "onset_time": "4-6 weeks",
                    "efficacy": 0.60,
                    "side_effects": ["Sexual dysfunction", "Nausea", "Insomnia (initially)"]
                },
                "snri_class": {
                    "drugs": ["Venlafaxine", "Duloxetine", "Desvenlafaxine"],
                    "target": "Serotonin and norepinephrine reuptake inhibition",
                    "efficacy": 0.65,
                    "best_for": "Anxiety disorders and depression"
                },
                "anxiolytic_class": {
                    "drugs": ["Benzodiazepines (Lorazepam, Alprazolam)"],
                    "mechanism": "GABA-A agonist",
                    "onset_time": "Minutes to hours",
                    "addiction_risk": "High; use limited to acute episodes",
                    "caution": "Not for long-term use due to dependence"
                },
                "time_to_response": "Typically 4-8 weeks at therapeutic dose"
            },
            "spiritual_counseling": {
                "quranic_basis": "Q2:269 - 'Allah grants wisdom to whom He wills'",
                "mechanism": "Meaning-making and purposeful living",
                "integration_with_clinical_therapy": "Complementary, not replacement",
                "elements": [
                    "Quranic guidance on trials and ease",
                    "Community support (Ummah)",
                    "Prayer practices (Salah)",
                    "Charitable giving (Zakah, Sadaqah)"
                ],
                "efficacy": "Enhanced when integrated with CBT and medication"
            },
        }

    def psychological_disorder_mechanism(self, disorder_type: str) -> Dict[str, Any]:
        """
        Explain neurobiological mechanism of psychological disorder.

        Args:
            disorder_type: Type of disorder

        Returns:
            Detailed mechanism explanation with neurotransmitter and brain region involvement
        """
        if disorder_type not in self.disorder_profiles:
            return {"status": "Disorder type not in database"}

        profile = self.disorder_profiles[disorder_type]

        return {
            "disorder": disorder_type,
            "quranic_reference": profile.get("quranic_reference", ""),
            "neurobiological_basis": profile.get("neurobiological_basis", ""),
            "diagnostic_criteria": profile.get("dsm_criteria", {}),
            "neurotransmitter_abnormalities": profile.get("neurotransmitter_abnormalities", {}),
            "brain_region_involvement": profile.get("brain_region_involvement", []),
            "genetic_contribution": f"{profile.get('heritability', 0)*100:.0f}%",
            "prevalence": f"{profile.get('prevalence', 0)*100:.1f}%",
            "onset_timeline": profile.get("timeline", "Variable"),
            "mechanism_explanation": f"Dysfunction in {profile.get('neurobiological_basis', 'various')} systems leads to characteristic symptoms",
            "reversibility": "Highly responsive to integrated treatment (therapy + medication)"
        }

    def anxiety_depression_model(
        self,
        baseline_nt_profile: Optional[NeurotransmitterProfile] = None
    ) -> Dict[str, Any]:
        """
        Model anxiety and depression as neurotransmitter dysregulation.

        Args:
            baseline_nt_profile: Optional baseline neurotransmitter profile

        Returns:
            Comprehensive model of anxiety/depression pathophysiology
        """
        # Default pathological profile
        if baseline_nt_profile is None:
            baseline_nt_profile = NeurotransmitterProfile(
                serotonin_level=120,  # Low (normal: 101-283)
                dopamine_level=30,  # Low (affects reward/motivation)
                norepinephrine_level=800,  # High (excess arousal)
                gaba_level=15,  # Low (inadequate inhibition)
                glutamate_level=80  # High (excess excitation)
            )

        # Normal values for reference
        normal_ranges = {
            "serotonin": (101, 283),
            "dopamine": (50, 100),
            "norepinephrine": (400, 1200),
            "gaba": (20, 40),
            "glutamate": (50, 70)
        }

        # Calculate dysfunction indices
        serotonin_deviation = (baseline_nt_profile.serotonin_level - normal_ranges["serotonin"][0]) / (normal_ranges["serotonin"][1] - normal_ranges["serotonin"][0])
        dopamine_deviation = (baseline_nt_profile.dopamine_level - normal_ranges["dopamine"][0]) / (normal_ranges["dopamine"][1] - normal_ranges["dopamine"][0])
        norepinephrine_deviation = (baseline_nt_profile.norepinephrine_level - normal_ranges["norepinephrine"][0]) / (normal_ranges["norepinephrine"][1] - normal_ranges["norepinephrine"][0])
        gaba_glutamate_ratio = baseline_nt_profile.gaba_level / (baseline_nt_profile.glutamate_level + 0.01)

        # Determine clinical presentation
        if serotonin_deviation < -0.2 and dopamine_deviation < -0.3:
            primary_disorder = "Major Depression"
            symptoms = ["Anhedonia", "Fatigue", "Hopelessness", "Loss of interest", "Sleep disturbance"]
        elif norepinephrine_deviation > 0.3 and gaba_glutamate_ratio < 0.3:
            primary_disorder = "Anxiety Disorder"
            symptoms = ["Hypervigilance", "Worry", "Physical tension", "Sleep disturbance", "Panic episodes"]
        else:
            primary_disorder = "Mixed Anxiety-Depression"
            symptoms = ["Depressed mood", "Anxiety", "Anhedonia", "Worry", "Fatigue"]

        return {
            "primary_diagnosis": primary_disorder,
            "neurotransmitter_profile": {
                "serotonin": {
                    "level": baseline_nt_profile.serotonin_level,
                    "normal_range": normal_ranges["serotonin"],
                    "status": "LOW" if baseline_nt_profile.serotonin_level < normal_ranges["serotonin"][0] else "NORMAL" if baseline_nt_profile.serotonin_level < normal_ranges["serotonin"][1] else "HIGH"
                },
                "dopamine": {
                    "level": baseline_nt_profile.dopamine_level,
                    "normal_range": normal_ranges["dopamine"],
                    "status": "LOW" if baseline_nt_profile.dopamine_level < normal_ranges["dopamine"][0] else "NORMAL" if baseline_nt_profile.dopamine_level < normal_ranges["dopamine"][1] else "HIGH"
                },
                "norepinephrine": {
                    "level": baseline_nt_profile.norepinephrine_level,
                    "status": "HIGH" if baseline_nt_profile.norepinephrine_level > normal_ranges["norepinephrine"][1] else "NORMAL" if baseline_nt_profile.norepinephrine_level > normal_ranges["norepinephrine"][0] else "LOW"
                },
                "gaba_glutamate_ratio": gaba_glutamate_ratio,
                "balance_status": "IMBALANCED" if gaba_glutamate_ratio < 0.4 else "BALANCED"
            },
            "presenting_symptoms": symptoms,
            "brain_region_dysfunction": {
                "prefrontal_cortex": "Hypoactive - impaired emotion regulation and decision-making",
                "amygdala": "Hyperactive - enhanced threat detection and emotional reactivity",
                "hippocampus": "Reduced volume - impaired memory and context processing",
                "anterior_cingulate": "Hyperactive - excessive error monitoring and worry"
            },
            "treatment_targets": {
                "medication": "SSRI to increase serotonin; consider SNRI for anxiety with depression",
                "psychotherapy": "CBT to address cognitive distortions; modify behavioral patterns",
                "lifestyle": "Exercise (increases dopamine), sleep (critical for neurotransmitter synthesis), nutrition"
            },
            "expected_response_timeline": {
                "week_1_2": "Potential side effects; no symptom improvement yet",
                "week_4_6": "First signs of improvement in sleep and anxiety",
                "week_8_12": "Significant mood and anxiety improvement",
                "week_12_16": "Maximum therapeutic response; reassess if inadequate"
            },
            "quranic_principle": "Q2:10 - Understanding the 'disease in the hearts' allows for targeted healing"
        }

    def cognitive_framework(self, thought_pattern: str) -> Dict[str, Any]:
        """
        Analyze cognitive thought pattern and associated distortions.

        Args:
            thought_pattern: Description of problematic thought pattern

        Returns:
            Cognitive framework analysis with therapy targets
        """
        # Identify cognitive distortions in the pattern
        identified_distortions = []
        for distortion_type, distortion_data in self.cognitive_distortions.items():
            if any(word in thought_pattern.lower() for word in ["always", "never", "everyone", "nobody"]):
                if "overgeneralization" == distortion_type:
                    identified_distortions.append(distortion_type)
            elif any(word in thought_pattern.lower() for word in ["worst", "disaster", "terrible"]):
                if "catastrophizing" == distortion_type:
                    identified_distortions.append(distortion_type)
            elif "my fault" in thought_pattern.lower() or "because of me" in thought_pattern.lower():
                if "personalization" == distortion_type:
                    identified_distortions.append(distortion_type)

        return {
            "original_thought": thought_pattern,
            "identified_distortions": identified_distortions or ["Potential thought distortion present"],
            "distortion_details": [
                self.cognitive_distortions.get(d, {}) for d in identified_distortions[:3]
            ],
            "cognitive_therapy_approach": {
                "step_1_awareness": "Recognize and label the distorted thought",
                "step_2_evidence": "Examine evidence for and against the thought",
                "step_3_alternatives": "Generate realistic alternative thoughts",
                "step_4_behavioral_test": "Test predictions through behavioral experiments",
                "step_5_skill_development": "Build coping strategies for future similar thoughts"
            },
            "rational_alternative_thought": "Replace with evidence-based, balanced perspective",
            "quranic_framework": "Q49:12 - Avoid assumptions; Q2:256 - 'No compulsion in religion' - thoughts are not facts"
        }

    def trauma_response(self, trauma: TraumaMemory) -> Dict[str, Any]:
        """
        Model PTSD trauma response and neurobiological changes.

        Args:
            trauma: Trauma memory characteristics

        Returns:
            PTSD pathophysiology and recovery timeline
        """
        # Estimate PTSD severity based on parameters
        severity_score = (
            (trauma.intrusion_frequency_per_week / 7) * 0.3 +
            (trauma.avoidance_behaviors / 10) * 0.2 +
            (trauma.emotional_intensity / 10) * 0.3 +
            (trauma.dissociation_episodes_per_week / 5) * 0.2
        )
        severity_score = min(1.0, severity_score)

        # Timeline of brain adaptation/sensitization
        chronicity_factor = min(trauma.years_since_event / 5, 1.0)  # Caps at 5 years

        return {
            "trauma_characteristics": {
                "event_type": trauma.event_type,
                "years_since_event": trauma.years_since_event,
                "chronicity_factor": round(chronicity_factor, 2)
            },
            "symptom_severity": {
                "intrusion_symptoms_per_week": trauma.intrusion_frequency_per_week,
                "avoidance_behaviors_count": trauma.avoidance_behaviors,
                "emotional_intensity_0_10": trauma.emotional_intensity,
                "dissociation_episodes_per_week": trauma.dissociation_episodes_per_week,
                "overall_severity_score": round(severity_score, 2),
                "severity_classification": "SEVERE" if severity_score > 0.6 else "MODERATE" if severity_score > 0.3 else "MILD"
            },
            "neurobiological_changes": {
                "amygdala": "Hyperactive - enhanced threat detection; low threshold for fear activation",
                "prefrontal_cortex": "Hypoactive - impaired fear extinction and emotion regulation",
                "hippocampus": "Smaller volume; fragmented trauma memory processing",
                "default_mode_network": "Overactive - rumination and re-experiencing",
                "neurotransmitter_imbalance": "Elevated norepinephrine (hyperarousal); low serotonin; GABA dysfunction"
            },
            "trauma_memory_processing": {
                "flashbacks_mechanism": "Sensory (visual/olfactory) reminders trigger amygdala without prefrontal processing",
                "fragmentation": "Memory not integrated into coherent narrative",
                "triggers": "Environmental cues associated with trauma",
                "avoidance_function": "Prevents re-triggering but maintains disorder"
            },
            "treatment_modalities": {
                "trauma_focused_cbt": "Process traumatic memory; restructure meaning; efficacy 50-60%",
                "emdr": "Eye movement desensitization and reprocessing; efficacy 50-60%",
                "medications": "SSRIs for mood/anxiety; prazosin for nightmares",
                "mindfulness": "Present-moment awareness to interrupt flashbacks"
            },
            "recovery_timeline": {
                "weeks_1_4": "Safety and stability; psychoeducation",
                "weeks_4_16": "Trauma processing and memory work",
                "weeks_16_52": "Integration and consolidation; prevention of relapse",
                "beyond_1_year": "Ongoing maintenance; lifestyle integration"
            },
            "quranic_healing_principle": "Q94:5-6 - 'So surely with hardship comes ease, surely with hardship comes ease' - Recovery is possible; healing follows suffering"
        }

    def healing_modality_integration(
        self,
        disorder: str,
        patient_preference: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Recommend integrated healing approach combining clinical and spiritual modalities.

        Args:
            disorder: Type of psychological disorder
            patient_preference: Patient's preferred modality (medication, therapy, spiritual, etc.)

        Returns:
            Integrated treatment plan combining modalities
        """
        disorder_key = disorder.lower().replace(" ", "_")

        # Select primary treatment based on disorder
        treatment_recommendations = {
            "major_depression": ["Psychopharmacology (SSRI)", "Cognitive Behavioral Therapy", "Quranic Recitation Therapy"],
            "anxiety_disorder": ["Cognitive Behavioral Therapy", "Mindfulness Meditation", "Psychopharmacology (SSRI or SNRI)"],
            "post_traumatic_stress_disorder": ["Trauma-Focused CBT", "EMDR", "Psychopharmacology", "Spiritual Counseling"],
        }

        primary_treatments = treatment_recommendations.get(disorder_key, ["Comprehensive assessment needed"])

        return {
            "diagnosed_disorder": disorder,
            "recommended_integrated_approach": {
                "medical_component": primary_treatments[0] if primary_treatments else "",
                "psychological_component": primary_treatments[1] if len(primary_treatments) > 1 else "",
                "spiritual_component": primary_treatments[2] if len(primary_treatments) > 2 else "Spiritual counseling",
            },
            "treatment_timeline": {
                "phase_1_stabilization": "Weeks 0-4 - Establish safety and stability; initiate medication if indicated",
                "phase_2_active_treatment": "Weeks 4-16 - Psychotherapy sessions (weekly); medication adjustment",
                "phase_3_consolidation": "Weeks 16-52 - Ongoing therapy (bi-weekly); skill consolidation",
                "phase_4_maintenance": "Months 12+ - Monthly check-ins; relapse prevention",
            },
            "spiritual_integration": {
                "quranic_recitation": "Daily practice; contemplation of relevant Surahs (e.g., Q94 for ease after hardship)",
                "community_support": "Participation in Masjid/Mosque community; group support",
                "meaningful_practice": "Connection to spiritual purpose and practice",
                "faith_resilience": "Enhanced through spiritual counseling integrated with clinical care"
            },
            "success_factors": [
                "Consistent treatment engagement",
                "Medication compliance if prescribed",
                "Regular psychotherapy attendance",
                "Lifestyle modifications (sleep, exercise, nutrition)",
                "Spiritual practice and community connection",
                "Social support system activation"
            ],
            "expected_outcomes": {
                "response_rate": "60-70% show significant improvement with integrated treatment",
                "remission_rate": "40-50% achieve clinical remission within 6-12 months",
                "timeline": "Median time to improvement is 8-12 weeks"
            }
        }


if __name__ == "__main__":
    # Example usage
    mental_health = MentalHealthModel()

    # Depression mechanism
    depression_mech = mental_health.psychological_disorder_mechanism("major_depression")
    print("Major Depression Mechanism:")
    print(f"  Neurobiological basis: {depression_mech['neurobiological_basis']}")

    # Anxiety-depression model
    anxiety_depression = mental_health.anxiety_depression_model()
    print(f"\nAnxiety-Depression Model:")
    print(f"  Primary diagnosis: {anxiety_depression['primary_diagnosis']}")
    print(f"  Treatment targets: {anxiety_depression['treatment_targets']['medication']}")

    # PTSD response
    trauma = TraumaMemory(
        event_type="Motor vehicle accident",
        years_since_event=2,
        intrusion_frequency_per_week=4,
        avoidance_behaviors=5,
        emotional_intensity=7.5,
        dissociation_episodes_per_week=1
    )
    ptsd = mental_health.trauma_response(trauma)
    print(f"\nPTSD Assessment:")
    print(f"  Severity: {ptsd['symptom_severity']['severity_classification']}")
    print(f"  Recommended treatments: {[list(m.keys())[0] for m in ptsd['treatment_modalities'].values()]}")
