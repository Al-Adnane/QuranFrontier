"""QuranSemanticInterlingua: a formal schema that turns a verse into a structured
semantic object a math-only reader can parse.

This model does **not** generate tafsīr and does **not** issue rulings.

It encodes only what the verse itself states, using a closed schema:

    addressee / speechAct / deonticStatus / predicates /
    quantities / conditions / temporal / analogy / consequence

Verses with no explicit semantic content are returned as `ABSTAIN`, never filled
in with guesswork.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from research.cqrf.core.abjad import ABJAD_MASHRIQI
from research.cqrf.core.guardrails import assert_epistemologically_safe
from research.cqrf.core.normalizer import ARABIC_ALPHABET_28 as S28

ROOT = Path(__file__).resolve().parents[3]
DATASET = ROOT / "research" / "cqrf" / "data" / "surah_002_1_286_cqrf.json"

#: closed vocabularies
SPEECH_ACTS = {
    "declaration", "command", "prohibition", "permission", "parable",
    "warning", "promise", "narrative", "question",
}
DEONTIC_STATUSES = {
    "none", "obligation", "prohibition", "permission", "limit",
    "recommendation", "conditional_permission",
}


def _p(subject: str, predicate: str, obj: str = "",
       condition: str = "", source: str = "") -> Dict[str, str]:
    return {
        "subject": subject,
        "predicate": predicate,
        "object": obj,
        "condition": condition,
        "source": source,
    }


#: Hand-curated semantic schema. Only verses whose text yields formal content are here.
SEMANTIC_SCHEMA: Dict[str, Dict[str, Any]] = {
    "2:255": {
        "addressee": ["humanity"],
        "speechAct": "declaration",
        "deonticStatus": "none",
        "predicates": [
            _p("Allah", "no_deity_except_Him"),
            _p("Allah", "is_Ever_Living"),
            _p("Allah", "is_Self_Sustaining"),
            _p("drowsiness", "does_not_overtake", "Allah"),
            _p("sleep", "does_not_overtake", "Allah"),
            _p("Allah", "owns", "whatever_is_in_heavens_and_earth"),
            _p("intercession", "requires_permission_of", "Allah"),
            _p("Allah", "knows", "what_is_before_and_after"),
            _p("creation", "does_not_encompass", "anything_of_His_knowledge_except_what_He_wills"),
            _p("Allah", "has", "Kursi_extending_over_heavens_and_earth"),
            _p("Allah", "is", "Most_High"),
            _p("Allah", "is", "Most_Great"),
        ],
        "quantities": [],
        "conditions": [],
        "temporal": [],
        "analogy": [],
        "consequence": [],
        "source": "2:255",
    },
    "2:180": {
        "addressee": ["believers"],
        "speechAct": "command",
        "deonticStatus": "obligation",
        "predicates": [
            _p("believer", "makes_bequest_for", "parents_and_near_relatives",
               condition="death_approaches_and_leaves_wealth"),
            _p("bequest", "according_to", "what_is_acceptable"),
            _p("duty", "is_upon", "the_righteous"),
        ],
        "quantities": [],
        "conditions": ["death_approaches", "leaves_wealth"],
        "temporal": ["when_death_approaches"],
        "analogy": [],
        "consequence": [],
        "source": "2:180",
    },
    "2:184": {
        "addressee": ["believers"],
        "speechAct": "command",
        "deonticStatus": "obligation",
        "predicates": [
            _p("fasting", "is_for", "limited_number_of_days"),
            _p("ill_or_travelling_person", "makes_up", "equal_number_of_other_days",
               condition="ill_or_on_journey"),
            _p("able_person", "feeds", "poor_person",
               condition="unable_to_fast_with_hardship"),
            _p("volunteer", "does_good", "", condition="volunteers_excess"),
            _p("fasting", "is_best_for", "you"),
        ],
        "quantities": [
            {"quantity": "limited number of days"}
        ],
        "conditions": ["ill", "on_journey", "able_but_hardship", "volunteers"],
        "temporal": [],
        "analogy": [],
        "consequence": ["better_for_you_if_you_knew"],
        "source": "2:184",
    },
    "2:185": {
        "addressee": ["believers"],
        "speechAct": "command",
        "deonticStatus": "obligation",
        "predicates": [
            _p("Ramadan", "is_month_in_which", "Quran_was_revealed"),
            _p("Quran", "is", "guidance_for_people"),
            _p("Quran", "contains", "clear_proofs_of_guidance_and_criterion"),
            _p("whoever", "sights_month", "fasts_it"),
            _p("ill_or_travelling_person", "makes_up", "equal_number_of_other_days",
               condition="ill_or_on_journey"),
            _p("Allah", "intends", "ease"),
            _p("Allah", "does_not_intend", "hardship"),
            _p("believer", "completes", "the_period"),
            _p("believer", "glorifies", "Allah"),
        ],
        "quantities": [],
        "conditions": ["sights_month", "ill", "on_journey"],
        "temporal": ["Ramadan"],
        "analogy": [],
        "consequence": ["perhaps_you_will_be_grateful"],
        "source": "2:185",
    },
    "2:228": {
        "addressee": ["believers"],
        "speechAct": "command",
        "deonticStatus": "obligation",
        "predicates": [
            _p("divorced_women", "wait", "three_periods"),
            _p("divorced_women", "must_not_conceal", "what_Allah_created_in_wombs",
               condition="believe_in_Allah_and_Last_Day"),
            _p("husbands", "have_more_right_to_take_back", "wives",
               condition="want_reconciliation"),
            _p("wives", "have", "similar_rights_to_what_is_expected"),
            _p("husbands", "have", "a_degree_over_wives"),
        ],
        "quantities": [
            {"quantity": "three_periods"}
        ],
        "conditions": ["believe_in_Allah_and_Last_Day", "want_reconciliation"],
        "temporal": ["three_periods"],
        "analogy": [],
        "consequence": [],
        "source": "2:228",
    },
    "2:229": {
        "addressee": ["believers"],
        "speechAct": "command",
        "deonticStatus": "limit",
        "predicates": [
            _p("divorce", "is", "twice"),
            _p("husband", "either_keeps_or_releases", "wife"),
            _p("husband", "must_not_take", "what_he_gave_them",
               condition="unless_both_fear_limits_of_Allah"),
            _p("wife", "ransoms_herself",
               condition="fear_limits_of_Allah"),
            _p("believers", "must_not_transgress", "limits_of_Allah"),
            _p("transgressors", "are", "wrongdoers"),
        ],
        "quantities": [{"quantity": "twice"}],
        "conditions": ["fear_limits_of_Allah"],
        "temporal": [],
        "analogy": [],
        "consequence": ["transgressors_are_wrongdoers"],
        "source": "2:229",
    },
    "2:230": {
        "addressee": ["believers"],
        "speechAct": "command",
        "deonticStatus": "prohibition",
        "predicates": [
            _p("wife_after_third_divorce", "is_not_lawful_to", "former_husband"),
            _p("wife_after_third_divorce", "may_marry", "another_husband",
               condition="after_third_divorce"),
            _p("wife_and_former_husband", "may_return_to_each_other",
               condition="latter_husband_divorces_or_dies_and_they_can_keep_limits"),
            _p("Allah", "makes_clear", "limits"),
        ],
        "quantities": [{"quantity": "third_divorce"}],
        "conditions": ["after_third_divorce", "can_keep_limits"],
        "temporal": [],
        "analogy": [],
        "consequence": [],
        "source": "2:230",
    },
    "2:233": {
        "addressee": ["believers"],
        "speechAct": "command",
        "deonticStatus": "obligation",
        "predicates": [
            _p("mothers", "nurse_children", "two_complete_years"),
            _p("father", "provides", "mothers_provision_and_clothing"),
            _p("no_person", "is_charged_beyond", "capacity"),
            _p("no_mother", "is_harmed_through", "child"),
            _p("no_father", "is_harmed_through", "child"),
            _p("heir", "has", "duty_like_father"),
            _p("parents", "may_wean_by", "mutual_consent_and_consultation"),
            _p("substitute_nursing", "requires", "payment_according_to_what_is_acceptable"),
            _p("believers", "fear", "Allah"),
        ],
        "quantities": [{"quantity": "two_complete_years"}],
        "conditions": ["mutual_consent", "substitute_nursing"],
        "temporal": ["two_complete_years"],
        "analogy": [],
        "consequence": ["Allah_is_Seeing_of_what_you_do"],
        "source": "2:233",
    },
    "2:234": {
        "addressee": ["believers"],
        "speechAct": "command",
        "deonticStatus": "obligation",
        "predicates": [
            _p("wife_of_deceased", "waits", "four_months_and_ten_days"),
            _p("after_term", "no_blame_for", "acceptable_manner"),
            _p("Allah", "is_aware_of", "what_you_do"),
        ],
        "quantities": [
            {"quantity": "four_months"},
            {"quantity": "ten_days"},
        ],
        "conditions": ["leave_wives_behind"],
        "temporal": ["four_months_and_ten_days"],
        "analogy": [],
        "consequence": ["no_blame_after_term"],
        "source": "2:234",
    },
    "2:261": {
        "addressee": ["believers"],
        "speechAct": "parable",
        "deonticStatus": "none",
        "predicates": [
            _p("spenders", "are_likened_to", "grain_that_grows_seven_ears",
               condition="spend_in_way_of_Allah"),
            _p("each_ear", "contains", "hundred_grains"),
            _p("Allah", "multiplies", "reward_for_whom_He_wills"),
            _p("Allah", "is", "all_Encompassing_and_Knowing"),
        ],
        "quantities": [
            {"quantity": "seven_ears"},
            {"quantity": "hundred_grains_per_ear"},
        ],
        "conditions": ["spend_in_way_of_Allah"],
        "temporal": [],
        "analogy": ["seed_to_grain_multiplication"],
        "consequence": ["Allah_multiplies_for_whom_He_wills"],
        "source": "2:261",
    },
    "2:282": {
        "addressee": ["believers"],
        "speechAct": "command",
        "deonticStatus": "obligation",
        "predicates": [
            _p("believers", "record_debt_in_writing",
               condition="debt_is_for_specified_term"),
            _p("scribe", "writes_between_parties_in_justice"),
            _p("scribe", "must_not_refuse", "to_write"),
            _p("debtor", "dictates", "terms",
               condition="able_to_dictate"),
            _p("scribe", "fears", "Allah"),
            _p("scribe", "omits", "nothing"),
            _p("guardian", "dictates_in_justice",
               condition="debtor_limited_or_weak_or_unable_to_dictate"),
            _p("contracting_parties", "bring", "two_witnesses_from_among_your_men"),
            _p("if_two_men_not_available", "bring", "one_man_and_two_women"),
            _p("one_woman", "may_err", "", condition="witnessing"),
            _p("other_woman", "reminds", "her", condition="one_errs"),
            _p("witnesses", "must_not_refuse", "when_called"),
            _p("believers", "do_not_be_weary", "to_write_small_or_large"),
            _p("written_contract", "is", "more_just"),
            _p("written_contract", "is", "stronger_evidence"),
            _p("written_contract", "is", "more_likely_to_prevent_doubt"),
            _p("immediate_transaction", "exempts", "writing"),
            _p("believers", "take", "witnesses_when_concluding_contract"),
            _p("believers", "must_not_harm", "scribe_or_witness"),
            _p("believers", "fear", "Allah"),
            _p("Allah", "teaches", "you"),
            _p("Allah", "is", "Knowing_of_all_things"),
        ],
        "quantities": [
            {"quantity": "two_witnesses_from_men"},
            {"quantity": "one_man_and_two_women"},
        ],
        "conditions": [
            "debt_for_specified_term",
            "debtor_limited_or_weak_or_unable_to_dictate",
            "two_men_not_available",
            "immediate_transaction",
            "concluding_contract",
        ],
        "temporal": ["specified_term"],
        "analogy": [],
        "consequence": [
            "more_just_in_sight_of_Allah",
            "stronger_evidence",
            "more_likely_to_prevent_doubt",
            "grave_disobedience_if_harm_is_done",
        ],
        "source": "2:282",
    },
}


#: Typed predicates, equations and state machine for two verses, carried over unchanged from
#: quran_meaning_to_math.py (archived 2026-12-25).
FORMAL_DETAIL: Dict[str, Dict[str, Any]] = {
    "2:282": {
        "domain": "contract_law",
        "entities": [
            "believers", "debtor", "creditor", "scribe",
            "witness", "guardian", "Allah",
        ],
        "predicates": [
            {
                "type": "obligation",
                "subject": "believers",
                "action": "record_debt_in_writing",
                "condition": "debt_is_for_a_specified_term",
                "source": "Qur'an 2:282",
            },
            {
                "type": "obligation",
                "subject": "scribe",
                "action": "write_between_parties_in_justice",
                "source": "Qur'an 2:282",
            },
            {
                "type": "prohibition",
                "subject": "scribe",
                "action": "refuse_to_write",
                "source": "Qur'an 2:282",
            },
            {
                "type": "obligation",
                "subject": "debtor",
                "action": "dictate_the_terms",
                "condition": "debtor_is_able",
                "source": "Qur'an 2:282",
            },
            {
                "type": "obligation",
                "subject": "scribe",
                "action": "fear_Allah_and_omit_nothing",
                "source": "Qur'an 2:282",
            },
            {
                "type": "condition",
                "subject": "debtor",
                "condition": (
                    "limited_understanding OR weak OR unable_to_dictate"
                ),
                "consequence": "guardian_dictates_in_justice",
                "source": "Qur'an 2:282",
            },
            {
                "type": "obligation",
                "subject": "contracting_parties",
                "action": "bring_two_witnesses_from_among_your_men",
                "source": "Qur'an 2:282",
            },
            {
                "type": "condition",
                "subject": "witnesses",
                "condition": "two_men_not_available",
                "consequence": "one_man_and_two_women",
                "reason": "so_if_one_errs_the_other_can_remind_her",
                "source": "Qur'an 2:282",
            },
            {
                "type": "prohibition",
                "subject": "witnesses",
                "action": "refuse_when_called",
                "source": "Qur'an 2:282",
            },
            {
                "type": "obligation",
                "subject": "contracting_parties",
                "action": "do_not_be_weary_to_write",
                "scope": "small_or_large, for its specified term",
                "source": "Qur'an 2:282",
            },
            {
                "type": "value",
                "subject": "written_contract",
                "property": "more_just, stronger_evidence, less_doubt",
                "source": "Qur'an 2:282",
            },
            {
                "type": "exception",
                "subject": "immediate_transaction_among_you",
                "consequence": "no_blame_if_not_written",
                "source": "Qur'an 2:282",
            },
            {
                "type": "obligation",
                "subject": "contracting_parties",
                "action": "take_witnesses_when_you_conclude_a_contract",
                "source": "Qur'an 2:282",
            },
            {
                "type": "prohibition",
                "subject": "scribe_or_witness",
                "action": "be_harmed",
                "source": "Qur'an 2:282",
            },
        ],
        "equations": [
            # witness substitution forced by the verse's own rule
            "2 * w(man) = 1 * w(man) + 2 * w(woman)",
            "w(woman) = 0.5 * w(man)",
        ],
        "state_machine": {
            "states": [
                "debt_for_specified_term",
                "written_contract",
                "immediate_transaction",
            ],
            "transitions": [
                {
                    "from": "debt_for_specified_term",
                    "to": "written_contract",
                    "trigger": "record_debt_in_writing",
                },
                {
                    "from": "debt_for_specified_term",
                    "to": "immediate_transaction",
                    "condition": "same_sitting_and_no_credit_deferment",
                },
                {
                    "from": "immediate_transaction",
                    "to": "settled",
                    "condition": "no_blame_if_not_written",
                },
            ],
        },
        "epistemic": {
            "knowledgeSource": "Allah_teaches_you",
            "attribute": "Allah_is_Knowing_of_all_things",
        },
    },
    "2:261": {
        "domain": "multiplication_example",
        "entities": ["spenders", "grain", "ears", "Allah"],
        "predicates": [
            {
                "type": "example",
                "subject": "spenders",
                "action": "likened_to_a_grain_that_grows_seven_ears",
                "source": "Qur'an 2:261",
            },
            {
                "type": "quantity",
                "subject": "each_ear",
                "value": "100_grains",
                "source": "Qur'an 2:261",
            },
            {
                "type": "agent",
                "subject": "Allah",
                "action": "multiplies_for_whom_He_wills",
                "source": "Qur'an 2:261",
            },
        ],
        "equations": [
            "7 * 100 = 700",
        ],
        "epistemic": {
            "knowledgeSource": "Allah_multiplies_for_whom_He_wills",
        },
    },
}


def _coin_value(d: int) -> int:
    from research.cqrf.ml.coins import coin_minima
    return coin_minima(d, sorted({ABJAD_MASHRIQI[c] - 1 for c in S28}))[d]


class QuranSemanticInterlinguaModel:
    """Maps a verse to a formal semantic object. Abstains when nothing is encodable."""

    def __init__(self) -> None:
        if not DATASET.is_file():
            raise FileNotFoundError(f"missing dataset: {DATASET}")
        doc = json.loads(DATASET.read_text("utf-8"))
        self.records = {r["verseKey"]: r for r in doc["records"]}
        self.dataset_sha = doc["manifest"]["datasetSha256"]

    # ------------------------------------------------------------------
    def _formal_layer(self, verse_key: str) -> Dict[str, Any]:
        r = self.records[verse_key]
        m = r["level4_auxiliaryMetrics"]
        lf = m["letterFunctionals"]
        ell, alpha = lf["ell"], lf["alpha"]
        d = alpha - ell
        c = _coin_value(d)
        return {
            "status": "EXACT",
            "parikh": m["parikh"].get("nonzero") or {},
            "ell": ell,
            "alpha": alpha,
            "d": d,
            "c(d)": c,
            "slack": ell - c,
            "wordCount": m["wordCount"],
            "letterCount_sigma28": m["letterCount_sigma28"],
        }

    # ------------------------------------------------------------------
    def _citations(self, verse_key: str, limit: int = 8) -> List[Dict[str, str]]:
        r = self.records[verse_key]
        out: List[Dict[str, str]] = []
        seen = set()
        for lvl in ("level2_classicalScholarship", "level3_methodology"):
            for _k, val in (r.get(lvl) or {}).items():
                if not isinstance(val, list):
                    continue
                for cit in val:
                    if not isinstance(cit, dict) or not cit.get("scholarName"):
                        continue
                    row = {
                        "scholar": cit.get("scholarName", ""),
                        "work": cit.get("workTitle", ""),
                        "discipline": cit.get("discipline", ""),
                        "locator": cit.get("locator", ""),
                        "sha256": (cit.get("contentSha256") or "")[:12],
                    }
                    sig = json.dumps(row, sort_keys=True, ensure_ascii=False)
                    if sig in seen:
                        continue
                    seen.add(sig)
                    out.append(row)
        return out[:limit]

    # ------------------------------------------------------------------
    def predict(self, verse_key: str) -> Dict[str, Any]:
        r = self.records[verse_key]
        schema = SEMANTIC_SCHEMA.get(verse_key)
        formal = self._formal_layer(verse_key)
        if schema is None:
            out = {
                "verseKey": verse_key,
                "textUthmani": r["level1_textualFoundation"]["textUthmani"],
                "translation": r["level1_textualFoundation"].get("translation"),
                "formalLayer": formal,
                "semanticLayer": {
                    "status": "ABSTAIN",
                    "reason": "no formal semantic content encoded for this verse",
                },
                "tafsirCitations": self._citations(verse_key),
                "provenance": {
                    "modelVersion": "QSI-0.1",
                    "datasetSha256": self.dataset_sha,
                    "encodedVerses": sorted(SEMANTIC_SCHEMA),
                },
                "disclaimer": (
                    "formal schema over verse text only; "
                    "no tafsīr, no ruling, no spiritual score"
                ),
            }
            assert_epistemologically_safe(out)
            return out

        out = {
            "verseKey": verse_key,
            "textUthmani": r["level1_textualFoundation"]["textUthmani"],
            "translation": r["level1_textualFoundation"].get("translation"),
            "formalLayer": formal,
            "semanticLayer": {
                "status": "ENCODED",
                **schema,
                **({"formalDetail": FORMAL_DETAIL[verse_key]} if verse_key in FORMAL_DETAIL else {}),
            },
            "tafsirCitations": self._citations(verse_key),
            "provenance": {
                "modelVersion": "QSI-0.1",
                "datasetSha256": self.dataset_sha,
                "schemaSource": "verse text itself, no external interpretation",
                "encodedVerses": sorted(SEMANTIC_SCHEMA),
            },
            "disclaimer": (
                "formal schema over verse text only; "
                "no tafsīr, no ruling, no spiritual score"
            ),
        }
        assert_epistemologically_safe(out)
        return out

    # ------------------------------------------------------------------
    def predict_surah(self, surah: int) -> List[Dict[str, Any]]:
        keys = sorted((k for k in self.records if k.startswith(f"{surah}:")),
                      key=lambda k: int(k.split(":")[1]))
        return [self.predict(k) for k in keys]


def build_surah_json(surah: int, out_path: Path) -> Path:
    model = QuranSemanticInterlinguaModel()
    rows = model.predict_surah(surah)
    payload = {
        "surah": surah,
        "modelVersion": "QSI-0.1",
        "datasetSha256": model.dataset_sha,
        "verses": rows,
        "encodedVerses": sorted(SEMANTIC_SCHEMA),
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=1, ensure_ascii=False), "utf-8")
    return out_path
