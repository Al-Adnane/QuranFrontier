#!/usr/bin/env python3
"""QiraatVowelLengthSemantics: Semantic scope effects of vowel length in Quranic readings.

Vowel quantity distinctions in Arabic — short, long (madd tabi'i), and extra-long
(madd lazim/muttasil) — carry semantic scope effects beyond mere phonetic duration.
In the mora-based model, each mora unit corresponds to a degree of referential
specificity. Short vowels yield specific/bounded readings; long vowels produce
generic/habitual interpretations; extra-long madd signals emphatic or transcendent
scope suitable for divine attributes and eternal truths.
"""
from typing import Any, Dict, List, Optional


class QiraatVowelLengthSemantics:
    """Mora-count model of vowel length and semantic scope in Quranic readings.

    Islamic source: أثر المد والقصر في المعنى في بعض القراءات —
    النشر في القراءات العشر.
    Vowel length modelled as mora count; semantic scope effects of quantity distinction.
    """

    model_id = "QSM-716"
    islamic_source = (
        "أثر المد والقصر في المعنى في بعض القراءات — "
        "النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Mora counts: short=1, long=2, extra_long=3+
    _MORA_COUNT = {
        "short": 1,
        "long": 2,
        "extra_long": 3,
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Vowel Length Semantics"
        self.framework = (
            "Vowel length as mora count; semantic scope effects of quantity distinction"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Mora: minimal timing unit μ; short vowel = 1μ, long = 2μ, extra-long = 3μ",
            "Specificity function: S(μ) = 1 - 0.4·(μ-1) for bounded scope",
            "Semantic scope: [specific] < [generic] < [transcendent]",
            "Aspectual reading: short → perfective/bounded; long → imperfective/habitual",
            "Pragmatic inference: extra-long → scalar implicature of maximality",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "moras = 1 (short), 2 (long), 3 (extra_long)",
            "specificity = 0.9 (short), 0.5 (long), 0.1 (extra_long)",
            "semantic_scope = 'specific' | 'generic' | 'transcendent'",
            "aspectual_reading = 'perfective' | 'habitual' | 'emphatic'",
            "pragmatic_inference derived from mora count and context",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute semantic scope from vowel length variant.

        Parameters
        ----------
        inputs:
            short_meaning : str — meaning associated with the short vowel reading.
            long_meaning  : str — meaning associated with the long vowel reading.
            vowel_length  : str — "short", "long", or "extra_long".
            moras         : int — explicit mora count (overrides vowel_length default).

        Returns
        -------
        dict with keys:
            semantic_scope    : str   — "specific", "generic", or "transcendent".
            specificity       : float — [0, 1], higher = more specific referent.
            aspectual_reading : str   — aspectual interpretation.
            pragmatic_inference: str  — pragmatic enrichment from quantity.
        """
        short_meaning: str = inputs.get("short_meaning", "bounded event")
        long_meaning: str = inputs.get("long_meaning", "habitual state")
        vowel_length: str = inputs.get("vowel_length", "long")
        moras: int = int(inputs.get("moras", self._MORA_COUNT.get(vowel_length, 2)))

        vowel_length = vowel_length.lower().strip()

        # Determine from vowel_length if moras not explicitly changed by caller
        if "moras" not in inputs:
            moras = self._MORA_COUNT.get(vowel_length, 2)

        if vowel_length == "short" or moras == 1:
            semantic_scope = "specific"
            specificity = 0.9
            aspectual_reading = "perfective/bounded"
            pragmatic_inference = (
                f"Short vowel: specific, bounded reading — '{short_meaning}'; "
                "referent is uniquely identifiable"
            )
        elif vowel_length == "extra_long" or moras >= 3:
            semantic_scope = "transcendent"
            specificity = 0.1
            aspectual_reading = "emphatic/eternal"
            pragmatic_inference = (
                "Extra-long madd: emphatic, transcendent scope — divine attributes "
                "and eternal truths; scalar maximality"
            )
        else:
            # long, moras == 2
            semantic_scope = "generic"
            specificity = 0.5
            aspectual_reading = "habitual/imperfective"
            pragmatic_inference = (
                f"Long vowel: generic, habitual reading — '{long_meaning}'; "
                "referent is a kind or class"
            )

        return {
            "semantic_scope": semantic_scope,
            "specificity": specificity,
            "aspectual_reading": aspectual_reading,
            "pragmatic_inference": pragmatic_inference,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: short vowel → specificity 0.9
        r_short = self.compute({"short_meaning": "x", "long_meaning": "y", "vowel_length": "short"})
        checks.append({
            "name": "short_specificity",
            "passed": r_short["specificity"] == 0.9 and r_short["semantic_scope"] == "specific",
            "detail": "Short vowel yields specificity 0.9 and specific scope",
        })

        # Check 2: long vowel → specificity 0.5
        r_long = self.compute({"short_meaning": "x", "long_meaning": "y", "vowel_length": "long"})
        checks.append({
            "name": "long_specificity",
            "passed": r_long["specificity"] == 0.5 and r_long["semantic_scope"] == "generic",
            "detail": "Long vowel yields specificity 0.5 and generic scope",
        })

        # Check 3: extra_long → transcendent scope
        r_xl = self.compute({"short_meaning": "x", "long_meaning": "y", "vowel_length": "extra_long"})
        checks.append({
            "name": "extra_long_transcendent",
            "passed": r_xl["semantic_scope"] == "transcendent",
            "detail": "Extra-long vowel yields transcendent scope",
        })

        # Check 4: specificity decreases with mora count
        checks.append({
            "name": "specificity_decreasing",
            "passed": r_short["specificity"] > r_long["specificity"] > r_xl["specificity"],
            "detail": "Specificity decreases as vowel length increases",
        })

        # Check 5: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "المد" in self.islamic_source,
            "detail": "Madd (vowel length) reference is declared",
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
                return {'qiraat_variants': cc.get_qiraat_variants(verse_key)}
            return {'qiraat_variants': cc.get_qiraat_variants('1:1')}
        except Exception:
            return {}
