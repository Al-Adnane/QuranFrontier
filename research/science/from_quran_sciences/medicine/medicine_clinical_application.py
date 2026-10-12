"""
Clinical Application Module for Quranic Medicine Applications
==============================================================
Implements clinical decision-making and patient management from the Quran:
- Q21:80: "And We taught him the making of coats of mail for you"
  (Knowledge/skill in healing arts)
- Q26:78-79: "Who created me and He guides me"
  (Seeking guidance through knowledge in treatment)

Models patient assessment, differential diagnosis, diagnostic test interpretation,
treatment planning using evidence-based medicine, and outcome prediction with
integration of Quranic principles and modern clinical guidelines.

Author: QuranFrontier AI System
License: Proprietary - QuranFrontier Project
"""

from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import math


@dataclass
class PatientPresentation:
    """Patient's clinical presentation."""
    chief_complaint: str
    symptom_duration_days: int
    symptoms: List[str]
    past_medical_history: List[str]
    medications: List[str]
    allergies: List[str]
    vital_signs: Dict[str, float]  # BP, HR, RR, Temp, O2 sat
    age: int
    sex: str


@dataclass
class DiagnosticTest:
    """Diagnostic test characteristics."""
    test_name: str
    sensitivity: float  # 0-1
    specificity: float  # 0-1
    positive_predictive_value: float  # 0-1
    negative_predictive_value: float  # 0-1
    cost_dollars: float
    turnaround_time_hours: int
    invasiveness: str  # non-invasive, minimally-invasive, invasive


@dataclass
class TreatmentOption:
    """Treatment plan option."""
    treatment_name: str
    mechanism_of_action: str
    efficacy_percent: float  # 0-100
    side_effect_profile: List[str]
    contraindications: List[str]
    cost_dollars_per_course: float
    duration_days: int


class DifferentialDiagnosis(Enum):
    """Common differential diagnoses for chief complaints."""
    CHEST_PAIN = "chest_pain"
    DYSPNEA = "dyspnea"
    ABDOMINAL_PAIN = "abdominal_pain"
    HEADACHE = "headache"
    FEVER = "fever"
    FATIGUE = "fatigue"


class ClinicalApplication:
    """
    Clinical Application class implementing evidence-based clinical decision-making
    integrated with Quranic principles of knowledge and wisdom (Q21:80, Q26:78-79).
    """

    def __init__(self):
        """Initialize clinical application module with diagnostic and treatment databases."""
        self.differential_diagnosis_database = self._initialize_ddx_database()
        self.diagnostic_tests_database = self._initialize_tests_database()
        self.clinical_guidelines = self._initialize_clinical_guidelines()
        self.likelihood_ratios = self._initialize_likelihood_ratios()

    def _initialize_ddx_database(self) -> Dict[str, Dict[str, Any]]:
        """Initialize differential diagnosis database."""
        return {
            "chest_pain": {
                "ddx_list": [
                    {
                        "diagnosis": "Acute Coronary Syndrome (ACS)",
                        "prevalence_in_presentation": 0.15,
                        "pathophysiology": "Coronary artery occlusion; myocardial ischemia",
                        "key_features": ["Central chest pain", "Radiation to arm/jaw", "Diaphoresis", "SOB"],
                        "danger_level": "CRITICAL - Life-threatening",
                        "time_to_decision": "Minutes",
                        "key_tests": ["ECG", "Troponin", "CXR"],
                        "red_flags": ["ST elevation", "Elevated troponin", "Hemodynamic instability"]
                    },
                    {
                        "diagnosis": "Pulmonary Embolism",
                        "prevalence_in_presentation": 0.10,
                        "pathophysiology": "Pulmonary artery thrombosis; ventilation-perfusion mismatch",
                        "key_features": ["Pleuritic chest pain", "SOB", "Tachycardia", "Leg swelling"],
                        "danger_level": "CRITICAL - Can be life-threatening",
                        "risk_factors": ["Immobility", "Surgery", "Malignancy", "Clotting disorder"],
                        "key_tests": ["D-dimer", "CT pulmonary angiography", "ECG"],
                    },
                    {
                        "diagnosis": "Pneumonia",
                        "prevalence_in_presentation": 0.15,
                        "pathophysiology": "Alveolar infection and consolidation",
                        "key_features": ["Fever", "Cough", "Pleuritic pain", "SOB"],
                        "danger_level": "MODERATE to CRITICAL depending on severity",
                        "key_tests": ["CXR", "CBC", "Blood cultures"],
                    },
                    {
                        "diagnosis": "Musculoskeletal pain",
                        "prevalence_in_presentation": 0.30,
                        "pathophysiology": "Muscle strain or costochondritis; nociceptive pain",
                        "key_features": ["Reproducible with palpation", "Positional", "Young patient"],
                        "danger_level": "LOW - Benign",
                        "key_tests": ["Physical examination", "ECG to rule out cardiac"],
                    },
                    {
                        "diagnosis": "Gastroesophageal reflux disease (GERD)",
                        "prevalence_in_presentation": 0.20,
                        "pathophysiology": "Acid reflux into esophagus",
                        "key_features": ["Epigastric location", "After meals", "Antacid responsive"],
                        "danger_level": "LOW - Benign but can indicate other pathology",
                        "key_tests": ["Clinical history", "Response to antacids"],
                    },
                ],
                "initial_assessment_priority": "Rule out life-threatening causes first (ACS, PE)"
            },
            "dyspnea": {
                "ddx_list": [
                    {
                        "diagnosis": "Pneumonia",
                        "prevalence": 0.15,
                        "key_features": ["Fever", "Cough", "Infiltrate on CXR"],
                        "critical": True
                    },
                    {
                        "diagnosis": "Congestive Heart Failure (CHF)",
                        "prevalence": 0.20,
                        "key_features": ["Orthopnea", "Edema", "Elevated JVP"],
                        "critical": True
                    },
                    {
                        "diagnosis": "Asthma/COPD exacerbation",
                        "prevalence": 0.25,
                        "key_features": ["Wheeze", "History of obstructive disease", "Reversibility"],
                        "critical": True
                    },
                    {
                        "diagnosis": "Pulmonary Embolism",
                        "prevalence": 0.10,
                        "key_features": ["Risk factors", "Pleuritic pain", "Tachycardia"],
                        "critical": True
                    },
                    {
                        "diagnosis": "Pneumothorax",
                        "prevalence": 0.05,
                        "key_features": ["Sudden onset", "CXR shows collapse"],
                        "critical": True
                    },
                ],
                "initial_assessment_priority": "Hypoxemia; airway; breathing; circulation"
            },
        }

    def _initialize_tests_database(self) -> Dict[str, DiagnosticTest]:
        """Initialize diagnostic test database."""
        return {
            "ecg": DiagnosticTest(
                test_name="Electrocardiogram (ECG)",
                sensitivity=0.50,
                specificity=0.95,
                positive_predictive_value=0.80,
                negative_predictive_value=0.70,
                cost_dollars=100,
                turnaround_time_hours=0.08,
                invasiveness="non_invasive"
            ),
            "troponin": DiagnosticTest(
                test_name="Troponin I (cardiac marker)",
                sensitivity=0.85,
                specificity=0.95,
                positive_predictive_value=0.92,
                negative_predictive_value=0.90,
                cost_dollars=50,
                turnaround_time_hours=1,
                invasiveness="non_invasive"
            ),
            "d_dimer": DiagnosticTest(
                test_name="D-dimer (PE marker)",
                sensitivity=0.95,
                specificity=0.30,
                positive_predictive_value=0.50,
                negative_predictive_value=0.98,
                cost_dollars=75,
                turnaround_time_hours=1,
                invasiveness="non_invasive"
            ),
            "cxr": DiagnosticTest(
                test_name="Chest X-ray",
                sensitivity=0.80,
                specificity=0.90,
                positive_predictive_value=0.85,
                negative_predictive_value=0.87,
                cost_dollars=150,
                turnaround_time_hours=0.5,
                invasiveness="non_invasive"
            ),
            "ct_pulmonary_angiography": DiagnosticTest(
                test_name="CT Pulmonary Angiography (CTPA)",
                sensitivity=0.95,
                specificity=0.98,
                positive_predictive_value=0.97,
                negative_predictive_value=0.98,
                cost_dollars=1500,
                turnaround_time_hours=1,
                invasiveness="minimally_invasive"
            ),
            "cbc": DiagnosticTest(
                test_name="Complete Blood Count (CBC)",
                sensitivity=0.60,
                specificity=0.85,
                positive_predictive_value=0.70,
                negative_predictive_value=0.80,
                cost_dollars=75,
                turnaround_time_hours=2,
                invasiveness="non_invasive"
            ),
            "blood_culture": DiagnosticTest(
                test_name="Blood Culture",
                sensitivity=0.70,
                specificity=0.99,
                positive_predictive_value=0.95,
                negative_predictive_value=0.90,
                cost_dollars=100,
                turnaround_time_hours=24,
                invasiveness="non_invasive"
            ),
        }

    def _initialize_clinical_guidelines(self) -> Dict[str, Dict[str, Any]]:
        """Initialize evidence-based clinical guidelines."""
        return {
            "sepsis_management": {
                "definition": "SIRS criteria + suspected infection",
                "immediate_actions": [
                    "Blood cultures before antibiotics",
                    "Broad-spectrum antibiotics within 1 hour",
                    "IV fluid resuscitation (30 mL/kg)",
                    "Lactate measurement",
                    "Vasopressor support if hypotensive"
                ],
                "key_metrics": ["Blood pressure", "Heart rate", "Lactate", "Urine output"],
                "mortality_reduction": "Each hour delay in antibiotics increases mortality by 7-8%"
            },
            "acs_management": {
                "initial_assessment": [
                    "12-lead ECG within 10 minutes",
                    "Serial troponins (baseline, 3 hours, 6 hours)",
                    "Aspirin 325 mg (if no contraindication)",
                    "Additional antiplatelet agent (loading dose)",
                    "Anticoagulation (heparin or LMWH)"
                ],
                "reperfusion_strategy": [
                    "PCI preferred if available <120 min",
                    "Thrombolysis if PCI not available <120 min"
                ],
                "time_is_muscle": "Door-to-balloon time <90 minutes is critical"
            },
            "pneumonia_management": {
                "outpatient_treatment": {
                    "drugs": ["Amoxicillin-clavulanate", "Macrolides"],
                    "duration": "7-14 days",
                    "follow_up": "Repeat CXR in 4-6 weeks"
                },
                "inpatient_treatment": {
                    "drugs": ["Beta-lactam + fluoroquinolone", "Beta-lactam + macrolide"],
                    "duration": "Typically 7-14 days",
                    "monitoring": "Daily assessment; consider switching if not improving by day 48"
                }
            },
        }

    def _initialize_likelihood_ratios(self) -> Dict[str, Dict[str, float]]:
        """Initialize likelihood ratios for clinical features."""
        return {
            "chest_pain_radiation_to_arm": {"lr_positive": 4.5, "lr_negative": 0.8},
            "chest_pain_pleuritic": {"lr_positive": 1.4, "lr_negative": 0.9},
            "dyspnea_with_orthopnea": {"lr_positive": 6.0, "lr_negative": 0.4},
            "fever_with_cough": {"lr_positive": 3.0, "lr_negative": 0.6},
            "leg_swelling_unilateral": {"lr_positive": 2.0, "lr_negative": 0.8},
        }

    def patient_assessment(self, presentation: PatientPresentation) -> Dict[str, Any]:
        """
        Perform comprehensive patient assessment.

        Args:
            presentation: Patient's clinical presentation

        Returns:
            Structured assessment including vital sign interpretation and risk stratification
        """
        # Vital sign interpretation
        vital_signs = presentation.vital_signs
        systolic_bp = vital_signs.get("systolic_bp", 120)
        hr = vital_signs.get("heart_rate", 70)
        rr = vital_signs.get("respiratory_rate", 16)
        temp = vital_signs.get("temperature", 37)
        o2_sat = vital_signs.get("o2_saturation", 95)

        # Hemodynamic stability
        if systolic_bp < 90 or hr > 120 or o2_sat < 90:
            hemodynamic_status = "UNSTABLE - Requires urgent intervention"
        elif systolic_bp < 100 or hr > 100 or o2_sat < 93:
            hemodynamic_status = "BORDERLINE - Requires close monitoring"
        else:
            hemodynamic_status = "STABLE"

        # Risk stratification
        risk_factors = len(presentation.past_medical_history) + len(presentation.allergies)
        if risk_factors > 3:
            risk_level = "HIGH RISK"
        elif risk_factors > 1:
            risk_level = "INTERMEDIATE RISK"
        else:
            risk_level = "LOW RISK"

        return {
            "patient_demographics": {
                "age": presentation.age,
                "sex": presentation.sex,
            },
            "chief_complaint": presentation.chief_complaint,
            "symptom_duration": f"{presentation.symptom_duration_days} days",
            "symptoms_list": presentation.symptoms,
            "vital_signs_interpretation": {
                "systolic_bp_mmHg": systolic_bp,
                "heart_rate_bpm": hr,
                "respiratory_rate_breaths_per_min": rr,
                "temperature_celsius": temp,
                "o2_saturation_percent": o2_sat,
                "hemodynamic_status": hemodynamic_status
            },
            "medical_history": {
                "past_medical_conditions": presentation.past_medical_history,
                "current_medications": presentation.medications,
                "allergies": presentation.allergies,
            },
            "risk_stratification": {
                "risk_level": risk_level,
                "risk_factors_count": risk_factors,
            },
            "assessment_summary": f"Patient presents with {presentation.chief_complaint} for {presentation.symptom_duration_days} days. Status: {hemodynamic_status}",
            "next_step": "Proceed with differential diagnosis development"
        }

    def differential_diagnosis(self, chief_complaint: str, key_features: List[str]) -> Dict[str, Any]:
        """
        Generate differential diagnosis based on presentation.

        Args:
            chief_complaint: Patient's chief complaint
            key_features: Key clinical features supporting diagnosis

        Returns:
            Ranked differential diagnosis with probabilities
        """
        chief_complaint_key = chief_complaint.lower().replace(" ", "_")

        if chief_complaint_key not in self.differential_diagnosis_database:
            return {"status": "Chief complaint not in database; manual assessment required"}

        ddx_data = self.differential_diagnosis_database[chief_complaint_key]
        ddx_list = ddx_data.get("ddx_list", [])

        # Score each diagnosis based on feature matching
        scored_ddx = []
        for diagnosis in ddx_list:
            matching_features = sum(1 for feature in key_features
                                   if any(kf.lower() in feature.lower() for kf in diagnosis.get("key_features", [])))
            feature_match_score = matching_features / max(len(diagnosis.get("key_features", [])), 1)

            scored_ddx.append({
                "diagnosis": diagnosis.get("diagnosis", "Unknown"),
                "base_prevalence": diagnosis.get("prevalence_in_presentation", diagnosis.get("prevalence", 0.05)),
                "feature_match_score": feature_match_score,
                "adjusted_probability": diagnosis.get("prevalence_in_presentation", 0.05) * (1 + feature_match_score),
                "danger_level": diagnosis.get("danger_level", "UNKNOWN"),
                "key_tests": diagnosis.get("key_tests", []),
                "pathophysiology": diagnosis.get("pathophysiology", ""),
            })

        # Sort by adjusted probability
        scored_ddx.sort(key=lambda x: x["adjusted_probability"], reverse=True)

        # Normalize probabilities to sum to 1
        total_prob = sum(d["adjusted_probability"] for d in scored_ddx)
        for diagnosis in scored_ddx:
            diagnosis["probability_percent"] = round((diagnosis["adjusted_probability"] / total_prob) * 100, 1)

        return {
            "chief_complaint": chief_complaint,
            "initial_assessment": f"Based on presentation: {', '.join(key_features)}",
            "differential_diagnosis_ranked": scored_ddx[:5],  # Top 5
            "assessment_priority": ddx_data.get("initial_assessment_priority", "Standard approach"),
            "critical_diagnoses": [d["diagnosis"] for d in scored_ddx if "CRITICAL" in d["danger_level"]],
            "next_step": "Select appropriate diagnostic tests based on top differentials",
            "quranic_principle": "Q21:80 - 'We taught him the making of coats of mail' - Knowledge guides diagnosis"
        }

    def diagnostic_test_interpretation(
        self,
        test_name: str,
        test_result: str,  # "positive", "negative", "abnormal", etc.
        pre_test_probability: float
    ) -> Dict[str, Any]:
        """
        Interpret diagnostic test using Bayes' theorem and likelihood ratios.

        Args:
            test_name: Name of diagnostic test
            test_result: Result of the test
            pre_test_probability: Pre-test probability of condition

        Returns:
            Post-test probability and clinical interpretation
        """
        if test_name.lower() not in self.diagnostic_tests_database:
            return {"status": "Test not in database"}

        test = self.diagnostic_tests_database[test_name.lower()]

        # Select likelihood ratio based on result
        if test_result.lower() in ["positive", "abnormal", "elevated"]:
            lr = test.sensitivity / (1 - test.specificity)
            posterior_odds = (pre_test_probability / (1 - pre_test_probability)) * lr
        else:  # negative, normal
            lr = (1 - test.sensitivity) / test.specificity
            posterior_odds = (pre_test_probability / (1 - pre_test_probability)) * lr

        # Convert odds to probability
        post_test_probability = posterior_odds / (1 + posterior_odds)

        # Clinical interpretation
        if post_test_probability > 0.9:
            interpretation = "High probability - Condition likely present; proceed with treatment/management"
        elif post_test_probability > 0.5:
            interpretation = "Moderate-to-high probability - Additional testing recommended"
        elif post_test_probability > 0.1:
            interpretation = "Low-to-moderate probability - Consider additional tests or observation"
        else:
            interpretation = "Low probability - Condition unlikely; consider alternative diagnoses"

        return {
            "test": test_name,
            "test_result": test_result,
            "test_characteristics": {
                "sensitivity": f"{test.sensitivity*100:.0f}%",
                "specificity": f"{test.specificity*100:.0f}%",
                "positive_predictive_value": f"{test.positive_predictive_value*100:.0f}%",
                "negative_predictive_value": f"{test.negative_predictive_value*100:.0f}%",
            },
            "probability_analysis": {
                "pre_test_probability_percent": round(pre_test_probability * 100, 1),
                "likelihood_ratio": round(lr, 2),
                "post_test_probability_percent": round(post_test_probability * 100, 1),
                "probability_change": round((post_test_probability - pre_test_probability) * 100, 1),
            },
            "clinical_interpretation": interpretation,
            "next_steps": {
                "if_positive": "Proceed with treatment initiation and monitoring" if post_test_probability > 0.7 else "Consider additional confirmatory testing",
                "if_negative": "Rule out diagnosis; pursue alternative diagnoses" if post_test_probability < 0.3 else "May repeat test or observe clinically"
            },
            "cost_efficiency": f"Cost: ${test.cost_dollars}; Turnaround: {test.turnaround_time_hours} hours"
        }

    def treatment_planning(
        self,
        diagnosis: str,
        patient_factors: Dict[str, Any],
        treatment_options: Optional[List[TreatmentOption]] = None
    ) -> Dict[str, Any]:
        """
        Develop evidence-based treatment plan personalized to patient.

        Args:
            diagnosis: Confirmed diagnosis
            patient_factors: Patient-specific factors (age, renal function, drug allergies, etc.)
            treatment_options: Optional list of treatment options

        Returns:
            Personalized treatment plan with evidence-based recommendations
        """
        # Retrieve guideline-based treatment
        diagnosis_key = diagnosis.lower().replace(" ", "_")
        guideline = self.clinical_guidelines.get(diagnosis_key, {})

        if not guideline:
            return {
                "diagnosis": diagnosis,
                "status": "Treatment guideline not in database; manual planning required"
            }

        # Default treatment options if not provided
        default_treatments = {
            "sepsis_management": [
                TreatmentOption(
                    treatment_name="Broad-spectrum antibiotics (Piperacillin-tazobactam)",
                    mechanism_of_action="Beta-lactam/beta-lactamase inhibitor combination",
                    efficacy_percent=75,
                    side_effect_profile=["Nausea", "Diarrhea", "Allergic reaction"],
                    contraindications=["Beta-lactam allergy"],
                    cost_dollars_per_course=200,
                    duration_days=7
                )
            ]
        }

        selected_treatments = treatment_options or default_treatments.get(diagnosis_key, [])

        # Check for contraindications
        allergies = patient_factors.get("allergies", [])
        age = patient_factors.get("age", 50)
        renal_function = patient_factors.get("renal_function", 1.0)

        treatment_recommendations = []
        for treatment in selected_treatments:
            contraindicated = any(allergy.lower() in treatment.contraindications[0].lower()
                                 for allergy in allergies
                                 if treatment.contraindications)

            dose_adjustment = "Standard" if renal_function > 0.5 else "Reduce dose for renal impairment"
            age_adjustment = "Monitor carefully" if age > 75 else "Standard dosing"

            treatment_recommendations.append({
                "treatment": treatment.treatment_name,
                "mechanism": treatment.mechanism_of_action,
                "efficacy_percent": treatment.efficacy_percent,
                "side_effects": treatment.side_effect_profile,
                "contraindicated": contraindicated,
                "contraindication_reason": "Patient allergy" if contraindicated else "None",
                "dosing": dose_adjustment,
                "age_considerations": age_adjustment,
                "duration": f"{treatment.duration_days} days",
                "cost": f"${treatment.cost_dollars_per_course}",
            })

        return {
            "diagnosis": diagnosis,
            "guideline_recommendations": guideline.get("initial_actions", []),
            "treatment_options": treatment_recommendations,
            "monitoring_parameters": {
                "objective_measures": ["Vital signs", "Laboratory values", "Imaging if indicated"],
                "response_assessment": "Reassess in 24-72 hours for clinical improvement",
                "failure_criteria": "No improvement or deterioration prompts escalation"
            },
            "patient_counseling": [
                "Medication adherence is critical for successful treatment",
                "Expected timeline for symptom improvement",
                "Red flags requiring immediate medical attention",
                "Follow-up appointment scheduling"
            ],
            "quranic_integration": "Q26:78-79 - Seeking guidance through knowledge for optimal treatment decisions",
            "evidence_basis": "Based on current clinical guidelines and evidence-based medicine"
        }

    def outcome_prediction(
        self,
        diagnosis: str,
        treatment_initiated: str,
        patient_factors: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Predict treatment outcomes and recovery trajectory.

        Args:
            diagnosis: Patient's diagnosis
            treatment_initiated: Type of treatment started
            patient_factors: Patient demographic and clinical factors

        Returns:
            Outcome prediction with recovery timeline and prognosis
        """
        age = patient_factors.get("age", 50)
        comorbidities = patient_factors.get("comorbidities", [])
        compliance_likelihood = patient_factors.get("medication_compliance", 0.7)

        # Base outcome rates (examples)
        base_recovery_rate = {
            "pneumonia": 0.85,
            "acute_coronary_syndrome": 0.70,
            "sepsis": 0.60,
        }

        diagnosis_key = diagnosis.lower().replace(" ", "_")
        base_rate = base_recovery_rate.get(diagnosis_key, 0.75)

        # Age adjustment (mortality increases with age)
        age_factor = 1.0 - (max(0, age - 50) * 0.005)  # ~0.5% per year above 50

        # Comorbidity adjustment
        comorbidity_factor = 1.0 - (len(comorbidities) * 0.15)  # 15% per comorbidity

        # Compliance factor
        compliance_factor = compliance_likelihood

        # Calculate adjusted recovery rate
        adjusted_recovery_rate = base_rate * age_factor * comorbidity_factor * compliance_factor
        adjusted_recovery_rate = max(0.2, min(0.95, adjusted_recovery_rate))  # Clamp between 20-95%

        # Recovery timeline estimate
        timeline_days = {
            "pneumonia": 7,
            "acute_coronary_syndrome": 30,
            "sepsis": 21,
        }
        base_timeline = timeline_days.get(diagnosis_key, 14)
        adjusted_timeline = base_timeline / (age_factor * (1 + len(comorbidities) * 0.2))

        return {
            "diagnosis": diagnosis,
            "treatment": treatment_initiated,
            "outcome_prediction": {
                "base_recovery_rate_percent": round(base_rate * 100, 1),
                "age_adjusted_factor": round(age_factor, 2),
                "comorbidity_adjusted_factor": round(comorbidity_factor, 2),
                "compliance_factor": round(compliance_factor, 2),
                "predicted_recovery_rate_percent": round(adjusted_recovery_rate * 100, 1),
            },
            "recovery_timeline": {
                "base_timeline_days": base_timeline,
                "age_and_comorbidity_adjusted_days": round(adjusted_timeline, 0),
                "expected_symptom_improvement": "First week",
                "expected_full_recovery": f"{round(adjusted_timeline)} days to {round(adjusted_timeline * 1.5)} days",
            },
            "prognosis": {
                "likelihood_category": "Excellent" if adjusted_recovery_rate > 0.80 else "Good" if adjusted_recovery_rate > 0.65 else "Fair" if adjusted_recovery_rate > 0.50 else "Poor",
                "mortality_risk_percent": round((1 - adjusted_recovery_rate) * 100, 1),
                "factors_improving_outcomes": ["Medication compliance", "Early intervention", "Absence of new complications"],
                "factors_worsening_outcomes": comorbidities + ["Non-compliance", "Resistant organisms"],
            },
            "monitoring_schedule": {
                "urgent_follow_up": "24-48 hours",
                "routine_follow_up": f"7-14 days",
                "resolution_confirmation": "4-6 weeks",
            },
            "patient_counseling_points": [
                "Expected recovery is promising with adherence to treatment",
                "Important to complete full course of medication",
                "Return immediately if symptoms worsen",
                "Follow-up appointments essential for monitoring"
            ]
        }


if __name__ == "__main__":
    # Example usage
    clinical = ClinicalApplication()

    # Patient assessment
    patient = PatientPresentation(
        chief_complaint="Chest pain",
        symptom_duration_days=3,
        symptoms=["Central chest pain", "Dyspnea", "Diaphoresis"],
        past_medical_history=["Hypertension", "Diabetes"],
        medications=["Lisinopril", "Metformin"],
        allergies=[],
        vital_signs={"systolic_bp": 145, "heart_rate": 95, "respiratory_rate": 18, "temperature": 37, "o2_saturation": 95},
        age=62,
        sex="M"
    )

    assessment = clinical.patient_assessment(patient)
    print("Patient Assessment:")
    print(f"  Hemodynamic status: {assessment['vital_signs_interpretation']['hemodynamic_status']}")
    print(f"  Risk level: {assessment['risk_stratification']['risk_level']}")

    # Differential diagnosis
    ddx = clinical.differential_diagnosis("Chest pain", ["Central chest pain", "Dyspnea", "Diaphoresis"])
    print(f"\nDifferential Diagnosis:")
    print(f"  Top diagnosis: {ddx['differential_diagnosis_ranked'][0]['diagnosis']}")
    print(f"  Probability: {ddx['differential_diagnosis_ranked'][0]['probability_percent']}%")

    # Test interpretation
    test_interpretation = clinical.diagnostic_test_interpretation("troponin", "positive", pre_test_probability=0.30)
    print(f"\nTroponin Test Interpretation:")
    print(f"  Pre-test probability: {test_interpretation['probability_analysis']['pre_test_probability_percent']}%")
    print(f"  Post-test probability: {test_interpretation['probability_analysis']['post_test_probability_percent']}%")

    # Outcome prediction
    outcome = clinical.outcome_prediction(
        "Acute Coronary Syndrome",
        "Primary PCI",
        {"age": 62, "comorbidities": ["Hypertension", "Diabetes"], "medication_compliance": 0.85}
    )
    print(f"\nOutcome Prediction:")
    print(f"  Recovery rate: {outcome['outcome_prediction']['predicted_recovery_rate_percent']}%")
    print(f"  Prognosis: {outcome['prognosis']['likelihood_category']}")
