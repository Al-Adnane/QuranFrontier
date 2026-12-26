"""QuranMeaningToMath: a source-grounded semantic-to-mathematical model.

This model does **not** generate tafsīr and does **not** invent meaning.

Its job is narrow and honest:

* take a verse
* extract only what the verse itself states as a formal, checkable structure
* attach the classical citations already present in the repository
* abstain explicitly when the verse does not yield formal content

This is the seed of a real "meaning → mathematics" model. It is symbolic, not
neural, because the bottleneck is not architecture — it is a trustworthy schema
and sourced predicates. A neural head can be added later once the schema is
populated by scholars and sources.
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

#: Predicates below are **in the verse text itself**. Nothing is inferred here.
_SEED: Dict[str, Dict[str, Any]] = {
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


class QuranMeaningToMathModel:
    """A symbolic, source-grounded model that turns a verse into formal predicates."""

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
        c = _coin_minima(d)[d]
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
        seed = _SEED.get(verse_key)
        formal = self._formal_layer(verse_key)
        if seed is None:
            out = {
                "verseKey": verse_key,
                "textUthmani": r["level1_textualFoundation"]["textUthmani"],
                "translation": r["level1_textualFoundation"].get("translation"),
                "formalLayer": formal,
                "meaningLayer": {
                    "status": "ABSTAIN",
                    "reason": "no formal predicates have been encoded for this verse yet",
                },
                "tafsirCitations": self._citations(verse_key),
                "provenance": {
                    "modelVersion": "QMM-0.1",
                    "datasetSha256": self.dataset_sha,
                    "seedVerses": sorted(_SEED),
                },
                "disclaimer": (
                    "source-grounded semantic extraction only; "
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
            "meaningLayer": {
                "status": "EXTRACTED_FROM_VERSE_TEXT",
                "domain": seed["domain"],
                "entities": seed["entities"],
                "predicates": seed["predicates"],
                "equations": seed["equations"],
                "stateMachine": seed.get("stateMachine"),
                "epistemic": seed.get("epistemic"),
            },
            "tafsirCitations": self._citations(verse_key),
            "provenance": {
                "modelVersion": "QMM-0.1",
                "datasetSha256": self.dataset_sha,
                "seedVerses": sorted(_SEED),
                "source": "verse text itself, no external interpretation",
            },
            "disclaimer": (
                "source-grounded semantic extraction only; "
                "no tafsīr, no ruling, no spiritual score"
            ),
        }
        assert_epistemologically_safe(out)
        return out


def _coin_minima(d_max: int) -> int:
    E = sorted({a - 1 for a in (ABJAD_MASHRIQI[c] for c in S28)})
    inf = 10 ** 9
    c = [inf] * (d_max + 1)
    c[0] = 0
    for e in E:
        for x in range(e, d_max + 1):
            if c[x - e] + 1 < c[x]:
                c[x] = c[x - e] + 1
    return c
