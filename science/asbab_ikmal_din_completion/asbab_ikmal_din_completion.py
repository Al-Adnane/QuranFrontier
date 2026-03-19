#!/usr/bin/env python3
"""AsbabIkmalDinCompletion: Performative speech-act closure model (QSM-746).

Occasion of Revelation: Al-Maidah 5:3. Revealed on the Day of Arafah in
year 10 AH, this verse declared the completion of the religion (deen). It is
the last verse concerning legal rulings to be revealed. Modelled as a
performative speech act constituting logical closure of the Islamic legal
corpus — once declared complete, no new obligatory rulings (fard) are added.
"""
from typing import Any, Dict, List, Optional


class AsbabIkmalDinCompletion:
    """Performative speech-act model for the completion of the Islamic legal corpus.

    Islamic source: أسباب نزول المائدة:٣ — يوم عرفة، آخر آية نزلت في الأحكام
    — أسباب النزول للواحدي.
    """

    model_id = "QSM-746"
    islamic_source = (
        "أسباب نزول المائدة:٣ — يوم عرفة، آخر آية نزلت في الأحكام "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    COMPLETION_DAY = "arafah"
    COMPLETION_YEAR = 10

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Ikmal Din Completion"
        self.framework = (
            "Performative speech act: completion as logical closure of legal corpus"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Legal corpus: L = {ruling_1, ..., ruling_n} — finite set of divine laws",
            "Closure predicate: complete(L) = True iff day='arafah' and year=10",
            "Seal index: S = 1.0 after completion, 0 < S < 1 before",
            "Post-completion additions: ∀ new_fard after completion: impossible",
            "Performative speech: uttering 'complete' constitutes completion",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "deen_complete = (day == 'arafah' and year_hijri == 10)",
            "seal_index = 1.0 if deen_complete else year_hijri / 10",
            "post_completion_additions = False (no new fard after completion)",
            "completion_date = '10 AH, Day of Arafah, 9 Dhul-Hijjah'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute the completion status of the Islamic legal corpus.

        Parameters
        ----------
        inputs:
            day                   : str  — name of the day (e.g., 'arafah').
            year_hijri            : int  — Hijri year.
            additional_laws_needed: bool — whether additional laws are needed.

        Returns
        -------
        dict with keys:
            deen_complete           : bool  — True if revelation is complete.
            completion_date         : str   — human-readable completion date.
            post_completion_additions: bool — False after completion.
            seal_index              : float — 1.0 at completion, partial before.
        """
        day: str = str(inputs.get("day", "")).lower()
        year_hijri: int = int(inputs.get("year_hijri", 10))
        _additional_laws_needed: bool = bool(inputs.get("additional_laws_needed", False))

        deen_complete = (day == self.COMPLETION_DAY and year_hijri == self.COMPLETION_YEAR)

        if deen_complete:
            seal_index = 1.0
            post_completion_additions = False
            completion_date = "10 AH, Day of Arafah, 9 Dhul-Hijjah"
        else:
            seal_index = min(0.99, year_hijri / self.COMPLETION_YEAR) if year_hijri > 0 else 0.0
            post_completion_additions = True  # still in progress
            completion_date = "pending"

        return {
            "deen_complete": deen_complete,
            "completion_date": completion_date,
            "post_completion_additions": post_completion_additions,
            "seal_index": seal_index,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_complete = self.compute({"day": "arafah", "year_hijri": 10})
        r_incomplete = self.compute({"day": "monday", "year_hijri": 5})

        # Check 1: complete on arafah year 10
        checks.append({
            "name": "complete_on_arafah",
            "passed": r_complete["deen_complete"] is True,
            "detail": "Deen is declared complete on Day of Arafah year 10 AH",
        })

        # Check 2: seal_index = 1.0 at completion
        checks.append({
            "name": "seal_index_one",
            "passed": r_complete["seal_index"] == 1.0,
            "detail": "Seal index is 1.0 at completion",
        })

        # Check 3: no post-completion additions
        checks.append({
            "name": "no_post_completion_additions",
            "passed": r_complete["post_completion_additions"] is False,
            "detail": "No new obligatory rulings after completion",
        })

        # Check 4: incomplete before completion
        checks.append({
            "name": "incomplete_before",
            "passed": r_incomplete["deen_complete"] is False,
            "detail": "Deen is not yet complete before the final day",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os, re
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            src = getattr(self, 'islamic_source', '')
            m = re.search(r'(\d+):(\d+)', src)
            if m:
                verse_key = f"{m.group(1)}:{m.group(2)}"
                return {'asbab': cc.get_asbab(verse_key)}
            return {'asbab': {}}
        except Exception:
            return {}
