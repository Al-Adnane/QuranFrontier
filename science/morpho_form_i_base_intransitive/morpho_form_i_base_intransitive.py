#!/usr/bin/env python3
"""MorphoFormIBaseIntransitive: Arabic Form I verb as base type in dependent type system.

Form I (الفعل المجرد الثلاثي) is the simplest triconsonantal verb form with three
vowel patterns (a-a, a-i, a-u) encoding activity, state, and quality respectively.
In category theory this is the base object: an intransitive predicate T: Entity → Prop
with arity 1. Vowel patterns function as subtype discriminators.
"""
from typing import Any, Dict, List, Optional


class MorphoFormIBaseIntransitive:
    """Form I triconsonantal verb modelled as intransitive predicate functor.

    Islamic source: الفعل المجرد الثلاثي (فَعَلَ/فَعِلَ/فَعُلَ) —
    كتاب سيبويه، شرح الشافية لابن الحاجب
    """

    model_id = "QSM-760"
    islamic_source = (
        "الفعل المجرد الثلاثي (فَعَلَ/فَعِلَ/فَعُلَ) — "
        "كتاب سيبويه، شرح الشافية لابن الحاجب"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    _VOWEL_PATTERN_MAP = {
        "a-a": ("activity", "kataba→write"),
        "a-i": ("state", "fahima→understand"),
        "a-u": ("quality", "hasuna→be beautiful"),
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Form I Base Intransitive"
        self.framework = (
            "Base type in dependent type system: intransitive predicate T: Entity → Prop"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Predicate type: T: Entity → Prop",
            "Arity: 1 (subject only, no object)",
            "Vowel pattern subtype: {a-a, a-i, a-u} as discriminated union",
            "Activity pattern (a-a): dynamic event predicate",
            "State pattern (a-i): stative predicate",
            "Quality pattern (a-u): dispositional/property predicate",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Form_I(root, pattern) : Entity → Prop",
            "a-a ↦ Activity(agent)",
            "a-i ↦ State(experiencer)",
            "a-u ↦ Quality(bearer)",
            "arity(Form_I_intransitive) = 1",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Classify Form I verb by vowel pattern.

        Parameters
        ----------
        inputs:
            root           : str  — triconsonantal root (e.g. 'k-t-b').
            vowel_pattern  : str  — one of 'a-a', 'a-i', 'a-u'.
            subject        : str  — the acting entity.

        Returns
        -------
        dict with keys:
            predicate_type : str  — 'activity' | 'state' | 'quality'.
            arity          : int  — always 1 for intransitive.
            action_type    : str  — example verb gloss.
            aspect_class   : str  — 'dynamic' | 'stative' | 'dispositional'.
        """
        root: str = inputs.get("root", "k-t-b")
        vowel_pattern: str = inputs.get("vowel_pattern", "a-a")
        subject: str = inputs.get("subject", "agent")

        if vowel_pattern not in self._VOWEL_PATTERN_MAP:
            vowel_pattern = "a-a"

        predicate_type, action_type = self._VOWEL_PATTERN_MAP[vowel_pattern]

        aspect_map = {
            "activity": "dynamic",
            "state": "stative",
            "quality": "dispositional",
        }
        aspect_class = aspect_map[predicate_type]

        return {
            "predicate_type": predicate_type,
            "arity": 1,
            "action_type": action_type,
            "aspect_class": aspect_class,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"root": "k-t-b", "vowel_pattern": "a-a", "subject": "zayd"})
        checks.append({
            "name": "activity_pattern",
            "passed": r1["predicate_type"] == "activity" and r1["arity"] == 1,
            "detail": "a-a pattern yields activity with arity 1",
        })

        r2 = self.compute({"root": "f-h-m", "vowel_pattern": "a-i", "subject": "zayd"})
        checks.append({
            "name": "state_pattern",
            "passed": r2["predicate_type"] == "state",
            "detail": "a-i pattern yields state",
        })

        r3 = self.compute({"root": "h-s-n", "vowel_pattern": "a-u", "subject": "zayd"})
        checks.append({
            "name": "quality_pattern",
            "passed": r3["predicate_type"] == "quality" and r3["aspect_class"] == "dispositional",
            "detail": "a-u pattern yields quality/dispositional",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "سيبويه" in self.islamic_source,
            "detail": "Sibawayhi grounding declared",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
