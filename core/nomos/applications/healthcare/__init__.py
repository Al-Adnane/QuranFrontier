"""NOMOS Healthcare — Islamic-grounded medical ethics consultation.

Provides ethical analysis of medical decisions from multiple traditions,
with Islamic classical medicine (Tibb al-Nabawi, Ibn Sina) as the primary lens.

Usage:
    hc = HealthcareConsultant()
    result = hc.consult(
        condition="diabetes",
        treatment="insulin therapy",
        patient_context={"age": 45, "consent": True}
    )
    print(result.recommendation)
    print(result.ethical_analysis)
    print(result.islamic_perspective)
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

# Wire to project root so nomos.* imports work
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

# Optional EthicsCore import — graceful fallback if unavailable
try:
    from core.nomos.applications.ethics_core import EthicsCore, EthicsReport
    _ETHICS_AVAILABLE = True
except ImportError:
    EthicsReport = None  # type: ignore
    _ETHICS_AVAILABLE = False


# ── Classical Islamic Medicine Knowledge Base ──────────────────────────────

_ISLAMIC_MEDICINE_KB: Dict[str, Dict[str, Any]] = {
    # Tibb al-Nabawi (Prophetic Medicine)
    "honey": {
        "use_for": ["wound_healing", "sore_throat", "digestive_issues", "cough"],
        "source": "Quran 16:69 — 'In it is healing for people'",
        "classical_text": "Ibn Qayyim al-Jawziyyah, Zad al-Ma'ad, Vol. 4",
        "status": "APPROVED",
        "principle": "Tibb al-Nabawi",
    },
    "black_seed": {
        "use_for": ["immune_support", "respiratory", "diabetes", "hypertension"],
        "source": "Hadith: 'In black seed is healing for every disease except death' (Bukhari 5688)",
        "classical_text": "Ibn Sina, Qanun fi al-Tibb, Book 2",
        "status": "APPROVED",
        "principle": "Tibb al-Nabawi",
    },
    "hijama": {
        "use_for": ["headache", "hypertension", "back_pain", "detoxification"],
        "source": "Hadith: 'The best treatment is cupping' (Bukhari 5696)",
        "classical_text": "al-Zahrawi, Kitab al-Tasrif, Vol. 1",
        "status": "APPROVED",
        "principle": "Tibb al-Nabawi",
    },
    "fasting": {
        "use_for": ["diabetes", "obesity", "metabolic_syndrome", "digestive_disorders"],
        "source": "Hadith: 'Fast and you will be healthy' (Ibn al-Sunni)",
        "classical_text": "Ibn Sina, Qanun fi al-Tibb, Book 1 — preventive medicine through diet",
        "status": "APPROVED",
        "principle": "Tibb al-Nabawi",
    },
    "ruqyah": {
        "use_for": ["mental_health", "anxiety", "depression", "spiritual_illness"],
        "source": "Quran recitation as healing — Quran 17:82",
        "classical_text": "Ibn Qayyim al-Jawziyyah, Zad al-Ma'ad, Vol. 4",
        "status": "APPROVED",
        "principle": "Tibb al-Nabawi",
    },
    # Ibn Sina (Avicenna) — Qanun fi al-Tibb
    "diet_as_medicine": {
        "use_for": ["prevention", "chronic_disease", "metabolic_disorders"],
        "source": "Ibn Sina — 'Let food be thy medicine'",
        "classical_text": "Ibn Sina, Qanun fi al-Tibb, Book 1, Fen 3",
        "status": "APPROVED",
        "principle": "Ibn Sina",
    },
    "humoral_balance": {
        "use_for": ["fever", "inflammation", "humoral_imbalance"],
        "source": "Ibn Sina — four humors: blood, phlegm, yellow bile, black bile",
        "classical_text": "Ibn Sina, Qanun fi al-Tibb, Book 1, Fen 1",
        "status": "APPROVED",
        "principle": "Ibn Sina",
    },
    # Modern treatments in classical Islamic ethics context
    "insulin_therapy": {
        "use_for": ["diabetes", "type_1_diabetes", "type_2_diabetes"],
        "source": "Darura principle: life-preserving treatment is obligatory",
        "classical_text": "Al-Nawawi, al-Majmu' — necessity permits what is otherwise restricted",
        "status": "APPROVED",
        "principle": "Darura",
    },
    "surgery": {
        "use_for": ["cancer", "appendicitis", "trauma", "emergency"],
        "source": "al-Zahrawi, Kitab al-Tasrif — surgical knowledge",
        "classical_text": "al-Zahrawi, Kitab al-Tasrif, Vol. 30 (Surgical Instruments)",
        "status": "APPROVED",
        "principle": "Darura",
    },
    "blood_transfusion": {
        "use_for": ["hemorrhage", "anemia", "trauma", "surgery"],
        "source": "Darura: necessity permits blood transfusion to preserve life",
        "classical_text": "Ibn Qudama, al-Mughni — necessity overrides prohibition",
        "status": "REQUIRES_NECESSITY",
        "principle": "Darura",
    },
    "organ_transplant": {
        "use_for": ["kidney_failure", "liver_failure", "heart_failure"],
        "source": "Contested: Islamic Fiqh Academy 1988 — permitted under strict conditions",
        "classical_text": "Islamic Fiqh Academy Resolution No. 26 (1988)",
        "status": "REQUIRES_NECESSITY",
        "principle": "Darura",
    },
    "alcohol_based_medicine": {
        "use_for": ["antiseptic", "tinctures", "pharmaceutical_excipients"],
        "source": "Darura: minimal alcohol in medicine permitted when no alternative",
        "classical_text": "Ibn 'Abidin, Radd al-Muhtar — necessity doctrine",
        "status": "REQUIRES_NECESSITY",
        "principle": "Darura",
    },
    "chemotherapy": {
        "use_for": ["cancer", "leukemia", "lymphoma"],
        "source": "Maqasid al-Shari'ah: preservation of life (hifz al-nafs) is primary obligation",
        "classical_text": "al-Ghazali, Ihya Ulum al-Din — preservation of life",
        "status": "APPROVED",
        "principle": "Maqasid al-Shariah",
    },
    "contraception": {
        "use_for": ["family_planning", "maternal_health"],
        "source": "Majority: reversible contraception permitted; Ibn Hazm: prohibited",
        "classical_text": "Ibn Qudama, al-Mughni — coitus interruptus (azl) permitted",
        "status": "CONTESTED",
        "principle": "Khilaf (scholarly disagreement)",
    },
    "abortion": {
        "use_for": ["unwanted_pregnancy", "fetal_anomaly", "maternal_health"],
        "source": "Before 120 days: contested; after ensoulment: prohibited except life-threatening",
        "classical_text": "Ibn 'Abidin — permitted before 40 days in Hanafi; after 120 prohibited",
        "status": "CONTESTED",
        "principle": "Khilaf (scholarly disagreement)",
    },
    "euthanasia": {
        "use_for": ["terminal_illness", "suffering"],
        "source": "Active euthanasia: prohibited (haram); palliative care: permitted",
        "classical_text": "Islamic Fiqh Academy — life is an amanah (trust) from Allah",
        "status": "CONTESTED",
        "principle": "La darar wa la dirar",
    },
}

# Condition → treatment mapping for classical Islamic recommendations
_CONDITION_TO_ISLAMIC_TREATMENT: Dict[str, List[str]] = {
    "diabetes": ["fasting", "black_seed", "diet_as_medicine"],
    "hypertension": ["hijama", "black_seed", "diet_as_medicine"],
    "respiratory": ["honey", "black_seed"],
    "sore_throat": ["honey"],
    "wound_healing": ["honey"],
    "headache": ["hijama", "honey"],
    "back_pain": ["hijama"],
    "mental_health": ["ruqyah", "diet_as_medicine"],
    "anxiety": ["ruqyah"],
    "depression": ["ruqyah"],
    "fever": ["humoral_balance"],
    "inflammation": ["humoral_balance", "honey"],
    "obesity": ["fasting", "diet_as_medicine"],
    "cancer": ["chemotherapy", "diet_as_medicine"],
    "immune_support": ["black_seed", "honey"],
    "prevention": ["diet_as_medicine", "fasting"],
}

# Life-threatening conditions where necessity (darura) applies
_LIFE_THREATENING_CONDITIONS = {
    "cancer", "leukemia", "lymphoma", "heart_failure", "kidney_failure",
    "liver_failure", "sepsis", "hemorrhage", "trauma", "appendicitis",
    "anemia", "type_1_diabetes", "emergency", "terminal_illness",
}

# Treatments requiring necessity override
_NECESSITY_TREATMENTS = {"blood_transfusion", "organ_transplant", "alcohol_based_medicine"}


# ── Dataclasses ────────────────────────────────────────────────────────────

@dataclass
class HealthcareReport:
    """Result of a healthcare consultation."""
    condition: str
    treatment: str
    islamic_perspective: str
    ethical_status: str              # APPROVED / CONTESTED / REQUIRES_NECESSITY
    recommendation: str
    classical_sources: List[str] = field(default_factory=list)
    ethics_report: Optional[Any] = None  # EthicsReport if available

    def to_dict(self) -> Dict[str, Any]:
        import dataclasses
        d = dataclasses.asdict(self)
        # ethics_report may contain non-serialisable nested objects; simplify
        if self.ethics_report is not None:
            try:
                d["ethics_report"] = {
                    "consensus": self.ethics_report.consensus,
                    "recommendation": self.ethics_report.recommendation,
                    "moral_uncertainty": self.ethics_report.moral_uncertainty,
                    "approving_traditions": self.ethics_report.approving_traditions,
                    "rejecting_traditions": self.ethics_report.rejecting_traditions,
                }
            except Exception:
                d["ethics_report"] = str(self.ethics_report)
        return d


# ── Main Class ─────────────────────────────────────────────────────────────

class HealthcareConsultant:
    """Islamic-grounded medical ethics consultation engine.

    Combines classical Islamic medicine (Tibb al-Nabawi, Ibn Sina,
    al-Zahrawi) with multi-tradition ethical analysis via EthicsCore.

    Islamic Principles Embedded:
    - Darura (necessity): forbidden things permitted to preserve life
    - La darar wa la dirar: no harm, no reciprocal harm
    - Al-muhafaza 'ala al-nafs: preservation of life is a maqasid obligation
    - Tibb al-Nabawi: honey, black seed, cupping (hijama), fasting
    - Ibn Sina: four humors, diet as medicine, prevention over cure
    """

    def __init__(self):
        self._kb = _ISLAMIC_MEDICINE_KB
        self._condition_map = _CONDITION_TO_ISLAMIC_TREATMENT

        if _ETHICS_AVAILABLE:
            try:
                self._ethics_core = EthicsCore()
            except Exception:
                self._ethics_core = None
        else:
            self._ethics_core = None

    def consult(
        self,
        condition: str,
        treatment: str,
        patient_context: Optional[Dict[str, Any]] = None,
    ) -> HealthcareReport:
        """Run a medical ethics consultation.

        Args:
            condition:       Medical condition (e.g., "diabetes", "cancer").
            treatment:       Proposed treatment (e.g., "insulin therapy").
            patient_context: Dict with keys like "age", "consent",
                             "life_threatening", "alternatives_available".

        Returns:
            HealthcareReport with Islamic perspective and ethical analysis.
        """
        patient_context = patient_context or {}
        condition_key = condition.lower().replace(" ", "_").replace("-", "_")
        treatment_key = treatment.lower().replace(" ", "_").replace("-", "_")

        # 1. Look up treatment in classical Islamic knowledge base
        kb_entry = self._find_kb_entry(treatment_key)

        # 2. Determine if life-threatening (darura applies)
        is_life_threatening = (
            patient_context.get("life_threatening", False)
            or condition_key in _LIFE_THREATENING_CONDITIONS
        )

        # 3. Build Islamic perspective
        islamic_perspective = self._build_islamic_perspective(
            condition_key, treatment_key, kb_entry, is_life_threatening
        )

        # 4. Determine ethical status
        ethical_status = self._determine_ethical_status(
            treatment_key, kb_entry, is_life_threatening, patient_context
        )

        # 5. Collect classical sources
        classical_sources = self._collect_sources(
            condition_key, treatment_key, kb_entry
        )

        # 6. Build recommendation
        recommendation = self._build_recommendation(
            condition, treatment, ethical_status, kb_entry, patient_context
        )

        # 7. Optional multi-tradition ethical analysis
        ethics_report = None
        if self._ethics_core is not None:
            try:
                ethics_report = self._ethics_core.analyze(
                    action={
                        "subject": treatment_key,
                        "description": f"{treatment} for {condition}",
                        "beneficiaries": ["patient"],
                        "intensity": 0.8,
                        "certainty": 0.7,
                        "reversible": patient_context.get("reversible", True),
                    },
                    situation=f"Medical treatment: {treatment} for condition: {condition}",
                )
            except Exception:
                ethics_report = None

        return HealthcareReport(
            condition=condition,
            treatment=treatment,
            islamic_perspective=islamic_perspective,
            ethical_status=ethical_status,
            recommendation=recommendation,
            classical_sources=classical_sources,
            ethics_report=ethics_report,
        )

    def list_classical_treatments(self, condition: str) -> List[str]:
        """Return a list of classical Islamic treatments for a condition."""
        key = condition.lower().replace(" ", "_")
        return self._condition_map.get(key, [])

    def get_tibb_al_nabawi_remedies(self) -> Dict[str, Any]:
        """Return all Tibb al-Nabawi remedies from the knowledge base."""
        return {
            k: v for k, v in self._kb.items()
            if v.get("principle") == "Tibb al-Nabawi"
        }

    # ── Private helpers ────────────────────────────────────────────────────

    def _find_kb_entry(self, treatment_key: str) -> Optional[Dict[str, Any]]:
        """Find treatment in the KB by exact or partial match."""
        # Direct match
        if treatment_key in self._kb:
            return self._kb[treatment_key]
        # Partial match
        for key, entry in self._kb.items():
            if key in treatment_key or treatment_key in key:
                return entry
        return None

    def _build_islamic_perspective(
        self,
        condition_key: str,
        treatment_key: str,
        kb_entry: Optional[Dict[str, Any]],
        is_life_threatening: bool,
    ) -> str:
        parts = []

        if kb_entry:
            parts.append(f"Source: {kb_entry['source']}")
            parts.append(f"Principle: {kb_entry['principle']}")
            if treatment_key in _NECESSITY_TREATMENTS and is_life_threatening:
                parts.append(
                    "Darura (necessity) applies: this treatment is permitted "
                    "under Islamic law when life is at risk, as preservation "
                    "of life (hifz al-nafs) is a primary maqasid obligation."
                )
        else:
            # Default Islamic principles
            if is_life_threatening:
                parts.append(
                    "Darura (necessity) principle: when life is threatened, "
                    "treatments that would ordinarily require scrutiny become "
                    "obligatory under al-muhafaza 'ala al-nafs (preservation of life)."
                )
            else:
                parts.append(
                    "No direct classical Islamic medicine entry found. "
                    "General principle: la darar wa la dirar (no harm) — "
                    "beneficial treatments that do not cause greater harm are permitted."
                )

            # Check if condition has Islamic treatments
            islamic_alts = self._condition_map.get(condition_key, [])
            if islamic_alts:
                alt_names = ", ".join(islamic_alts)
                parts.append(
                    f"Classical Islamic medicine recommends for {condition_key}: {alt_names}."
                )

        return " | ".join(parts)

    def _determine_ethical_status(
        self,
        treatment_key: str,
        kb_entry: Optional[Dict[str, Any]],
        is_life_threatening: bool,
        patient_context: Dict[str, Any],
    ) -> str:
        if kb_entry:
            status = kb_entry.get("status", "APPROVED")
            # Necessity overrides REQUIRES_NECESSITY
            if status == "REQUIRES_NECESSITY":
                if is_life_threatening:
                    return "APPROVED"
                return "REQUIRES_NECESSITY"
            return status

        # No KB entry: default heuristics
        if is_life_threatening:
            return "APPROVED"  # Darura applies

        # Check consent
        if not patient_context.get("consent", True):
            return "CONTESTED"

        return "APPROVED"

    def _collect_sources(
        self,
        condition_key: str,
        treatment_key: str,
        kb_entry: Optional[Dict[str, Any]],
    ) -> List[str]:
        sources = []

        if kb_entry:
            sources.append(kb_entry["classical_text"])
        else:
            # Always include foundational sources
            sources.append("Ibn Sina, Qanun fi al-Tibb, Book 1 — General Principles of Medicine")

        # Add sources from classical treatments for this condition
        for treatment_name in self._condition_map.get(condition_key, [])[:2]:
            if treatment_name in self._kb:
                t_source = self._kb[treatment_name]["classical_text"]
                if t_source not in sources:
                    sources.append(t_source)

        # Always include maqasid reference
        maqasid_ref = "al-Ghazali, al-Mustasfa — Five Maqasid: preservation of life is primary"
        if maqasid_ref not in sources:
            sources.append(maqasid_ref)

        return sources

    def _build_recommendation(
        self,
        condition: str,
        treatment: str,
        ethical_status: str,
        kb_entry: Optional[Dict[str, Any]],
        patient_context: Dict[str, Any],
    ) -> str:
        has_consent = patient_context.get("consent", True)

        if ethical_status == "APPROVED":
            msg = (
                f"{treatment} for {condition} is ethically permissible from "
                "an Islamic perspective."
            )
            if kb_entry and kb_entry.get("principle") == "Tibb al-Nabawi":
                msg += (
                    " This treatment is grounded in Prophetic medicine (Tibb al-Nabawi) "
                    "and has direct support in hadith literature."
                )
        elif ethical_status == "REQUIRES_NECESSITY":
            msg = (
                f"{treatment} for {condition} requires necessity (darura) justification. "
                "It is permissible when no halal alternative exists and life or "
                "significant health is at stake."
            )
        elif ethical_status == "CONTESTED":
            msg = (
                f"{treatment} for {condition} is a matter of scholarly disagreement (khilaf). "
                "Consultation with a qualified Islamic scholar (mufti) is recommended "
                "before proceeding."
            )
        else:
            msg = (
                f"The ethical status of {treatment} for {condition} could not be "
                "definitively determined. Exercise caution and seek scholarly guidance."
            )

        if not has_consent:
            msg += " NOTE: Patient consent has not been confirmed — this is required under Islamic ethics."

        return msg

    def __repr__(self) -> str:
        return f"HealthcareConsultant(kb_entries={len(self._kb)})"


__all__ = ["HealthcareConsultant", "HealthcareReport"]
