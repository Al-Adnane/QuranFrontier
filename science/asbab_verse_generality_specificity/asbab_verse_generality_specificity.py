#!/usr/bin/env python3
"""AsbabVerseGeneralitySpecificity: Scope logic for Quranic generalization (QSM-759).

Usul al-Fiqh principle: "Al-ibra bi-umum al-lafz la bi-khusus al-sabab"
(The criterion is the generality of the wording, not the specificity of the
occasion). Revelation may address a specific person or event, but the legal
ruling applies universally if the wording is general. Modelled as scope logic
with universal vs particular quantifiers mapping specific occasions to general
applicability.
"""
from typing import Any, Dict, List, Optional


class AsbabVerseGeneralitySpecificity:
    """Scope logic model for Quranic verse generalization from specific occasion.

    Islamic source: قاعدة: العبرة بعموم اللفظ لا بخصوص السبب — أصول الفقه
    — الشافعي والسيوطي في الإتقان.
    """

    model_id = "QSM-759"
    islamic_source = (
        "قاعدة: العبرة بعموم اللفظ لا بخصوص السبب — أصول الفقه "
        "— الشافعي والسيوطي في الإتقان"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Arabic universal quantifier words
    UNIVERSAL_SCOPE_WORDS = {"من", "كل", "أي", "جميع", "من"}

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Verse Generality Specificity"
        self.framework = (
            "Scope logic: generalization from specific occasion; universal vs particular quantifier"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Scope domain: D = {universal, particular} depending on wording",
            "Universal quantifier: ∀x P(x) — applies to all instances",
            "Particular quantifier: ∃x P(x) — applies to specific occasion only",
            "Generalizability: G = 0.9+ if scope_words ∈ {من, كل, أي}",
            "Applicability index: AI = G if general_wording else 0.3",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "quantifier_type = 'universal' if general_wording else 'particular'",
            "generalizability = 0.95 if any(w in UNIVERSAL_WORDS for w in scope_words) else 0.5",
            "applicability_index = generalizability if general_wording else 0.3",
            "legal_scope = 'all_people' if universal else 'specific_occasion'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute generalization scope of a verse from specific occasion.

        Parameters
        ----------
        inputs:
            specific_occasion: str       — description of the specific occasion.
            general_wording  : bool      — whether verse uses general wording.
            scope_words      : list[str] — Arabic words indicating scope.

        Returns
        -------
        dict with keys:
            legal_scope       : str   — 'all_people' or 'specific_occasion'.
            generalizability  : float — degree to which ruling generalises [0, 1].
            quantifier_type   : str   — 'universal' or 'particular'.
            applicability_index: float — overall applicability score [0, 1].
        """
        _specific_occasion: str = str(inputs.get("specific_occasion", ""))
        general_wording: bool = bool(inputs.get("general_wording", True))
        scope_words: List[str] = list(inputs.get("scope_words", []))

        # Check if any universal scope words present
        has_universal_word = any(w in self.UNIVERSAL_SCOPE_WORDS for w in scope_words)

        if has_universal_word:
            generalizability = 0.95
        elif general_wording:
            generalizability = 0.80
        else:
            generalizability = 0.50

        if general_wording:
            quantifier_type = "universal"
            legal_scope = "all_people"
            applicability_index = generalizability
        else:
            quantifier_type = "particular"
            legal_scope = "specific_occasion"
            applicability_index = 0.3

        return {
            "legal_scope": legal_scope,
            "generalizability": generalizability,
            "quantifier_type": quantifier_type,
            "applicability_index": applicability_index,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_general = self.compute({
            "specific_occasion": "man asked about prayer",
            "general_wording": True,
            "scope_words": ["من", "كل"],
        })
        r_specific = self.compute({
            "specific_occasion": "specific man",
            "general_wording": False,
            "scope_words": [],
        })

        # Check 1: general wording → universal quantifier
        checks.append({
            "name": "general_wording_universal",
            "passed": r_general["quantifier_type"] == "universal",
            "detail": "General wording yields universal quantifier type",
        })

        # Check 2: specific wording → particular quantifier
        checks.append({
            "name": "specific_wording_particular",
            "passed": r_specific["quantifier_type"] == "particular",
            "detail": "Specific wording yields particular quantifier type",
        })

        # Check 3: universal scope words boost generalizability
        checks.append({
            "name": "scope_words_boost",
            "passed": r_general["generalizability"] >= 0.9,
            "detail": "Universal scope words yield high generalizability",
        })

        # Check 4: applicability_index higher for general wording
        checks.append({
            "name": "general_higher_applicability",
            "passed": r_general["applicability_index"] > r_specific["applicability_index"],
            "detail": "General wording yields higher applicability index",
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
