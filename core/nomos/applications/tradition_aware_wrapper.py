"""Tradition-Aware Wrapper for NOMOS products.

Wraps NOMOS product consultations with multi-tradition perspective,
enriching outputs with comparative views from world traditions.

Usage:
    from core.nomos.applications.tradition_aware_wrapper import TraditionAwareWrapper

    wrapper = TraditionAwareWrapper()

    # Healthcare with tradition context
    result = wrapper.wrap_healthcare(
        condition="diabetes", treatment="insulin",
        traditions=["islamic", "jewish", "buddhist"]
    )
    print(result["tradition_perspectives"])

    # Legal with tradition comparison
    result = wrapper.wrap_legal(
        action="charging_interest", jurisdiction="islamic",
        compare_traditions=True
    )
    print(result["cross_tradition_view"])

    # Finance with tradition context
    result = wrapper.wrap_finance(
        instrument="sukuk", context="infrastructure_funding",
        traditions=["jewish", "christian", "stoic"]
    )
    print(result["tradition_perspectives"])
"""

from __future__ import annotations

import sys
import os
from typing import Dict, List, Any, Optional

# Ensure project root on path so traditions/ is importable
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(_HERE)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

# ── Domain knowledge embedded in the wrapper ─────────────────────────────────

_HEALTHCARE_TRADITION_KNOWLEDGE: Dict[str, Dict[str, str]] = {
    "islamic": {
        "general": (
            "Islamic bioethics: preservation of life (hifz al-nafs) is one of the five maqasid al-shari'ah. "
            "Darura (necessity) permits otherwise prohibited interventions when life is at risk. "
            "La darar wa la dirar: no harm to self or others. "
            "Tibb al-Nabawi (Prophetic Medicine) provides foundational guidance. "
            "Ibn Sina's Qanun fi al-Tibb: balance of humors; prevention before cure."
        ),
        "diabetes": (
            "Tayyibat (permissible wholesome food, Quran 2:168) — dietary discipline is an Islamic obligation. "
            "Darura: insulin and medical interventions are permitted even if derived from non-halal sources "
            "when necessary to preserve life. Patient has duty to seek treatment (al-tadawi)."
        ),
        "mental_health": (
            "Islamic psychology (ilm al-nafs): qalb (heart) is the seat of spiritual and emotional health. "
            "Dhikr (remembrance of Allah) as therapeutic practice. "
            "Sakinah (tranquility) as a gift from Allah (Quran 9:26, 48:4). "
            "Seeking professional help is permitted and encouraged."
        ),
    },
    "jewish": {
        "general": (
            "Pikuach nefesh: preservation of life overrides nearly all other commandments. "
            "Physicians are obligated to heal — healing is a divine command (Exodus 21:19). "
            "Rambam (Maimonides) integrated Greek medicine with Jewish law. "
            "The body belongs to God — one must care for it appropriately."
        ),
        "diabetes": (
            "Kashrut (dietary law) may require consultation when managing diabetes — "
            "dispensations available when life is at risk. "
            "Insulin: if derived from pork, permitted under pikuach nefesh. "
            "Shabbat violations permitted for medical emergencies."
        ),
        "mental_health": (
            "Mental illness recognised in Talmud — the shoteh (one lacking mental capacity) has reduced obligations. "
            "Obligation to seek medical treatment includes mental health treatment. "
            "Community support (kehilla) as therapeutic resource."
        ),
    },
    "buddhist": {
        "general": (
            "Medicine motivated by karuna (compassion) — the Jivaka model. "
            "Mental cultivation (citta bhavana) as foundational health practice. "
            "Mindfulness (sati) used in modern medicine (MBSR, DBT) with Buddhist roots. "
            "Body-mind interdependence: physical health supports spiritual practice."
        ),
        "diabetes": (
            "Right Livelihood includes right diet — moderation in all things. "
            "Mindful eating (sati in eating) as preventive practice. "
            "Compassion to self: seeking treatment is an act of self-compassion, not selfishness."
        ),
        "mental_health": (
            "Buddhist psychology: all mental suffering arises from greed, hatred, delusion (three poisons). "
            "Eightfold path as comprehensive mental health framework. "
            "Meditation: extensive clinical evidence for efficacy in anxiety, depression, PTSD."
        ),
    },
    "hindu": {
        "general": (
            "Ayurveda: holistic medicine balancing three doshas (vata, pitta, kapha). "
            "Prevention (swastha vritti) prioritised over cure. "
            "Dharma includes duty to maintain health to fulfil life's purposes (dharma, artha, kama, moksha). "
            "Charaka Samhita: physician's ethical code; truthfulness, compassion, knowledge."
        ),
        "diabetes": (
            "Madhumeha (sweet urine disease) — earliest documented description of diabetes in Charaka Samhita. "
            "Ayurvedic treatment: dietary modification, bitter melon (karela), fenugreek (methi). "
            "Modern treatment compatible with Ayurvedic principles of dietary regulation."
        ),
        "mental_health": (
            "Tri-dosha theory of mental illness: imbalanced vata (anxiety), pitta (anger), kapha (depression). "
            "Yoga and pranayama as evidence-based mental health interventions. "
            "Meditation tradition: extensive lineage in managing mental states."
        ),
    },
    "stoic": {
        "general": (
            "Dichotomy of control: focus on what is in our power (judgment, response to illness), "
            "not what is not (diagnosis, prognosis). "
            "Virtue (arete) maintained regardless of physical condition — the sick sage is still virtuous. "
            "Reason as guide to medical decisions."
        ),
        "mental_health": (
            "Stoic therapy: mental distress arises from false judgments about externals. "
            "Cognitive restructuring is a Stoic practice — directly influences modern CBT. "
            "Marcus Aurelius and Epictetus wrote extensively on managing pain and illness."
        ),
    },
}

_LEGAL_TRADITION_KNOWLEDGE: Dict[str, Dict[str, str]] = {
    "charging_interest": {
        "islamic": (
            "Riba (interest) is categorically prohibited in Islamic law (Quran 2:275-280, 3:130). "
            "Two types: riba al-nasi'ah (time-based interest) and riba al-fadl (commodity exchange surplus). "
            "Alternative: musharakah (equity partnership), mudarabah (profit-sharing), "
            "murabahah (cost-plus financing), ijara (leasing). "
            "Modern Islamic finance industry (~$3 trillion) built on riba-free instruments."
        ),
        "jewish": (
            "Ribbit (lending at interest to fellow Jews) prohibited (Leviticus 25:36-37). "
            "Heter iska: a legal partnership document allows investment returns that function like interest "
            "without technically being a loan. Widely used in Jewish commercial law."
        ),
        "christian": (
            "Usury historically prohibited by canon law (Council of Nicaea 325 CE); "
            "Aquinas: money is sterile, cannot breed (Summa II-II Q.78). "
            "Protestant Reformation largely abandoned usury prohibition (Calvin permitted moderate interest). "
            "Modern Christianity: no binding prohibition; emphasis on avoiding exploitation."
        ),
        "buddhist": (
            "No direct prohibition of interest in Vinaya Pitaka, but right livelihood (samma ajiva) "
            "excludes exploitation. Lending at exploitative rates inconsistent with metta and karuna."
        ),
        "confucian": (
            "Yi (righteousness) over li (profit): financial dealings must prioritise moral relationships. "
            "No formal prohibition, but usurious practices violate ren and yi."
        ),
        "stoic": (
            "Wealth is a preferred indifferent; interest-bearing loans permissible if conducted virtuously. "
            "Seneca received substantial income from loans — but cautioned against excess attachment to wealth."
        ),
    },
    "capital_punishment": {
        "islamic": (
            "Qisas (retaliation) principle: life for life is permitted with strict evidentiary requirements. "
            "Diya (blood money) as alternative; pardon by victim's family is recommended (Quran 2:178). "
            "High evidentiary bar (four witnesses for hudud). Scholars debate modern application."
        ),
        "jewish": (
            "Talmudic Sanhedrin: 71 judges required; if all vote for execution, acquit (bias toward mercy). "
            "R. Akiva and R. Tarfon: 'Had we been on the Sanhedrin, no one would ever have been executed.' "
            "(Makkot 1:10)"
        ),
        "christian": (
            "Catholic position evolved: John Paul II (Evangelium Vitae 1995) — capital punishment 'inadmissible'; "
            "Pope Francis confirmed this as Church teaching. Many denominations oppose capital punishment."
        ),
        "buddhist": (
            "Ahimsa: killing is prohibited. Engaged Buddhist movements universally oppose capital punishment. "
            "The Dhammaraja (just king) governs without killing — ideal of non-violent governance."
        ),
        "stoic": (
            "Cosmopolitanism: all humans share logos — capital punishment requires extreme justification. "
            "Marcus Aurelius was notably reluctant to order executions despite being emperor."
        ),
    },
}

_FINANCE_TRADITION_KNOWLEDGE: Dict[str, Dict[str, str]] = {
    "sukuk": {
        "islamic": (
            "Sukuk (Islamic bonds): asset-backed securities representing ownership in a tangible asset or project. "
            "Types: ijara sukuk, mudarabah sukuk, musharakah sukuk. "
            "Returns are rental income or profit-share, not interest. "
            "AAOIFI and IFSB standards govern issuance. Global market ~$800 billion."
        ),
        "jewish": (
            "Heter iska: a partnership document converts a loan into an investment, "
            "allowing returns resembling interest without violating ribbit prohibition. "
            "Structurally similar to musharakah in Islamic finance."
        ),
        "christian": (
            "Medieval European bonds (monti, rentes) developed partly to circumvent usury prohibition. "
            "Modern Catholic social teaching does not prohibit bonds; focuses on purpose of investment."
        ),
        "stoic": (
            "Wealth as preferred indifferent: investment instruments acceptable if purpose is virtuous. "
            "Stoic focus is on the investor's intent and use of returns."
        ),
    },
    "zakat_fund": {
        "islamic": (
            "Zakat: obligatory 2.5% annual levy on savings above nisab (~85g gold). "
            "Eight categories of recipients specified in Quran 9:60. "
            "Institutionalised as state function in early caliphate; modern zakat funds in Malaysia, etc."
        ),
        "jewish": (
            "Tzedakah: obligatory giving (1/10 minimum, 1/5 preferred). "
            "Communal charity (kehilla) fund for poor. "
            "Maimonides' eight levels — highest is enabling recipient's self-sufficiency."
        ),
        "christian": (
            "Tithe (10%): traditional in many denominations. "
            "Church poor fund; Catholic Charities, etc. "
            "Jubilee debt cancellation as structural alternative to charity."
        ),
        "buddhist": (
            "Dana (generosity) as first perfection — not percentage-based but motivated by non-attachment. "
            "Sangha as recipient of dana; community support structures."
        ),
        "confucian": (
            "Datong (Great Harmony) requires social welfare provision. "
            "Granary system (ever-normal granary) as historical implementation of social safety net."
        ),
    },
}


class TraditionAwareWrapper:
    """Wraps NOMOS product consultations with multi-tradition perspective.

    This class does not require NOMOS products to be running — it provides
    tradition-perspective enrichment that can be combined with product outputs.
    """

    DEFAULT_TRADITIONS = ["islamic", "jewish", "christian", "buddhist", "hindu", "stoic"]

    def __init__(self):
        self._registry = None
        self._registry_loaded = False

    def _get_registry(self):
        """Lazily load the traditions registry."""
        if not self._registry_loaded:
            try:
                from core.islamic.traditions.traditions_registry import TraditionsRegistry
                self._registry = TraditionsRegistry()
            except Exception:
                self._registry = None
            self._registry_loaded = True
        return self._registry

    def wrap_healthcare(
        self,
        condition: str,
        treatment: str,
        traditions: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Wrap a healthcare query with tradition perspectives.

        Args:
            condition: Medical condition (e.g. 'diabetes', 'mental_health').
            treatment: Proposed treatment (e.g. 'insulin', 'antidepressants').
            traditions: List of tradition names to include. Defaults to all major traditions.

        Returns:
            Dict with:
                - condition: str
                - treatment: str
                - tradition_perspectives: Dict[tradition -> str]
                - convergence: str (shared themes across traditions)
                - notes: str
        """
        if traditions is None:
            traditions = self.DEFAULT_TRADITIONS

        perspectives: Dict[str, str] = {}
        for trad in traditions:
            trad_data = _HEALTHCARE_TRADITION_KNOWLEDGE.get(trad, {})
            # Try condition-specific, then general
            view = trad_data.get(condition.lower(), trad_data.get("general", ""))
            if view:
                perspectives[trad] = view
            else:
                perspectives[trad] = (
                    f"No specific {condition} guidance in {trad} tradition data. "
                    f"General principle: preservation of life and relief of suffering are universal obligations."
                )

        convergence = (
            "All major traditions agree: preservation of life is a paramount duty. "
            "Seeking medical treatment is not only permitted but encouraged or obligatory. "
            "Compassion for the patient — not merely technical cure — is the healer's obligation."
        )

        return {
            "condition": condition,
            "treatment": treatment,
            "traditions_consulted": traditions,
            "tradition_perspectives": perspectives,
            "convergence": convergence,
            "notes": (
                f"This analysis surveys {len(perspectives)} traditions on {condition}/{treatment}. "
                "Consult qualified scholars for binding legal opinions (fatwa, responsum, etc.)."
            ),
        }

    def wrap_legal(
        self,
        action: str,
        jurisdiction: str = "islamic",
        compare_traditions: bool = True,
        traditions: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Wrap a legal query with tradition perspectives.

        Args:
            action: Legal action being evaluated (e.g. 'charging_interest', 'capital_punishment').
            jurisdiction: Primary jurisdiction (e.g. 'islamic', 'jewish', 'secular').
            compare_traditions: Whether to include cross-tradition comparison.
            traditions: Specific traditions to include.

        Returns:
            Dict with:
                - action: str
                - jurisdiction: str
                - primary_ruling: str
                - cross_tradition_view: Dict[tradition -> str] (if compare_traditions=True)
                - convergence: str
                - divergence_notes: str
        """
        if traditions is None:
            traditions = list(_LEGAL_TRADITION_KNOWLEDGE.get(action, {}).keys())
            if not traditions:
                traditions = ["islamic", "jewish", "christian", "buddhist"]

        action_data = _LEGAL_TRADITION_KNOWLEDGE.get(action, {})
        primary_ruling = action_data.get(
            jurisdiction,
            f"No pre-compiled ruling for '{action}' in {jurisdiction} jurisdiction. "
            "Consult qualified jurist.",
        )

        result: Dict[str, Any] = {
            "action": action,
            "jurisdiction": jurisdiction,
            "primary_ruling": primary_ruling,
        }

        if compare_traditions:
            cross_tradition: Dict[str, str] = {}
            for trad in traditions:
                view = action_data.get(trad, "")
                if view:
                    cross_tradition[trad] = view
                else:
                    cross_tradition[trad] = f"No pre-compiled data for '{action}' in {trad} tradition."
            result["cross_tradition_view"] = cross_tradition

            # Assess convergence
            has_prohibition = [t for t, v in cross_tradition.items() if "prohibit" in v.lower()]
            result["convergence"] = (
                f"Traditions with explicit prohibition of {action}: {', '.join(has_prohibition) or 'see details'}. "
                "All traditions emphasise that commercial dealings must serve justice and human dignity."
            )
            result["divergence_notes"] = (
                "Traditions differ significantly in scope, mechanism, and whether prohibition "
                "has evolved over time. Islamic and Jewish law have most developed alternative frameworks."
            )

        return result

    def wrap_finance(
        self,
        instrument: str,
        context: str = "",
        traditions: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Wrap a finance query with tradition perspectives.

        Args:
            instrument: Financial instrument (e.g. 'sukuk', 'zakat_fund', 'bond').
            context: Contextual description (e.g. 'infrastructure_funding').
            traditions: Traditions to consult.

        Returns:
            Dict with:
                - instrument: str
                - context: str
                - tradition_perspectives: Dict[tradition -> str]
                - islamic_compliance: str
                - convergence: str
        """
        if traditions is None:
            traditions = ["islamic", "jewish", "christian", "buddhist", "confucian", "stoic"]

        instrument_data = _FINANCE_TRADITION_KNOWLEDGE.get(
            instrument.lower().replace("-", "_").replace(" ", "_"), {}
        )

        perspectives: Dict[str, str] = {}
        for trad in traditions:
            view = instrument_data.get(trad, "")
            if view:
                perspectives[trad] = view
            else:
                perspectives[trad] = (
                    f"No pre-compiled data for '{instrument}' in {trad} tradition. "
                    "General principle: financial instruments must serve justice, avoid exploitation, "
                    "and align with the tradition's ethical framework."
                )

        islamic_view = instrument_data.get("islamic", "Consult Islamic finance scholar.")

        return {
            "instrument": instrument,
            "context": context,
            "traditions_consulted": traditions,
            "tradition_perspectives": perspectives,
            "islamic_compliance": islamic_view,
            "convergence": (
                "All traditions agree: financial instruments should serve real economic need, "
                "avoid exploitation of the vulnerable, and not generate wealth through mere "
                "passage of time at others' expense."
            ),
        }

    def get_available_traditions(self) -> List[str]:
        """Return list of traditions available in the knowledge base."""
        return sorted(
            set(list(_HEALTHCARE_TRADITION_KNOWLEDGE.keys()))
            | set(
                k
                for v in _LEGAL_TRADITION_KNOWLEDGE.values()
                for k in v.keys()
            )
            | set(
                k
                for v in _FINANCE_TRADITION_KNOWLEDGE.values()
                for k in v.keys()
            )
        )

    def get_registry_traditions(self) -> List[str]:
        """Return list of traditions available via TraditionsRegistry."""
        registry = self._get_registry()
        if registry:
            return registry.list_traditions()
        return []
