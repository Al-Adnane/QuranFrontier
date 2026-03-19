#!/usr/bin/env python3
"""PolysemyKalimaSpeechActTypes: Speech act theory for Quranic kalima.

Kalima (كلمة) in Lisan al-Arab carries: utterance/speech (كلام), Quran (القرآن),
divine command (الأمر), and the entity Isa/Jesus (المسيح). Using speech act theory,
each meaning maps to a distinct illocutionary force: propositional, declarative,
directive, or referential.
"""
from typing import Any, Dict, List, Optional


class PolysemyKalimaSpeechActTypes:
    """Speech act disambiguation for kalima using multi-type sum semantics.

    Islamic source: وَكَلِمَةُ اللَّهِ هِيَ الْعُلْيَا (التوبة:٤٠) — لسان العرب: كلمة: الكلام، القرآن، الأمر، العيسى (المسيح)
    """

    model_id = "QSM-725"
    islamic_source = "وَكَلِمَةُ اللَّهِ هِيَ الْعُلْيَا (التوبة:٤٠) — لسان العرب: كلمة: الكلام، القرآن، الأمر، العيسى (المسيح)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    TYPE_SIGNATURE = "UTTERANCE | DECREE | ENTITY | COMMAND"

    # Clue mapping for referent detection (all keys lowercase)
    CLUE_MAP = {
        "jesus":     ("entity",    "referential",    "Jesus/Isa as kalima of Allah",        "ENTITY"),
        "isa":       ("entity",    "referential",    "Jesus/Isa as kalima of Allah",        "ENTITY"),
        "messiah":   ("entity",    "referential",    "Jesus/Isa as kalima of Allah",        "ENTITY"),
        "command":   ("decree",    "directive",      "Divine imperative (kun/be)",          "DECREE"),
        "be":        ("decree",    "directive",      "Divine creative command 'kun fa-yakun'","DECREE"),
        "kun":       ("decree",    "directive",      "Divine creative command 'kun fa-yakun'","DECREE"),
        "recite":    ("utterance", "propositional",  "Spoken verbal expression",            "UTTERANCE"),
        "quran":     ("utterance", "declarative",    "Quranic scripture as divine speech",  "UTTERANCE"),
        "scripture": ("utterance", "declarative",    "Quranic scripture as divine speech",  "UTTERANCE"),
        "speak":     ("utterance", "propositional",  "Spoken verbal expression",            "UTTERANCE"),
    }

    DEFAULT = ("utterance", "propositional", "General spoken word or expression", "UTTERANCE")

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Kalima Speech Act Types"
        self.framework = "Speech act theory with multi-type sum; deontic + referential + propositional types"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Multi-type sum: KALIMA ≅ UTTERANCE | DECREE | ENTITY | COMMAND",
            "Illocutionary force: F(p) where F ∈ {assertive, directive, declarative, referential}",
            "Speech act: SA = <F, P, C> where F=force, P=propositional content, C=context",
            "Type injection: inj_T: T → KALIMA for each type T",
            "Deontic operator: OBL(p) for DECREE type; REF(x) for ENTITY type",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "kalima_type = match_clues(referent_clues) → TYPE",
            "illocutionary_force = FORCE_MAP[kalima_type]",
            "type_signature = 'UTTERANCE | DECREE | ENTITY | COMMAND'",
            "propositional_content = description of what is said/decreed/referred to",
            "entity_type: kalima(Isa) = ENTITY injection",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Classify kalima using speech act theory.

        Parameters
        ----------
        inputs:
            context       : str       — surrounding verse text.
            referent_clues: list[str] — clue words pointing to the referent.

        Returns
        -------
        dict with keys:
            kalima_type           : str — determined type (utterance/decree/entity/command).
            illocutionary_force   : str — speech act force.
            propositional_content : str — content description.
            type_signature        : str — sum type string.
        """
        context: str = inputs.get("context", "")
        referent_clues: List[str] = inputs.get("referent_clues", [])

        kalima_type, illocutionary_force, propositional_content, _type_tag = self.DEFAULT

        # Check clues (last match wins if multiple)
        for clue in referent_clues:
            c_lower = clue.lower()
            if c_lower in self.CLUE_MAP:
                kalima_type, illocutionary_force, propositional_content, _type_tag = self.CLUE_MAP[c_lower]

        # Also check context for clue words
        if kalima_type == "utterance":  # not yet overridden by referent_clues
            ctx_lower = context.lower()
            for clue_word, clue_data in self.CLUE_MAP.items():
                if clue_word in ctx_lower:
                    kalima_type, illocutionary_force, propositional_content, _type_tag = clue_data
                    break

        return {
            "kalima_type": kalima_type,
            "illocutionary_force": illocutionary_force,
            "propositional_content": propositional_content,
            "type_signature": self.TYPE_SIGNATURE,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: Isa clue → entity type
        r = self.compute({"context": "", "referent_clues": ["Isa"]})
        checks.append({
            "name": "isa_yields_entity",
            "passed": r["kalima_type"] == "entity",
            "detail": "Referent clue 'Isa' should yield entity type",
        })

        # Check 2: command/kun clue → decree type
        r2 = self.compute({"context": "", "referent_clues": ["kun"]})
        checks.append({
            "name": "kun_yields_decree",
            "passed": r2["kalima_type"] == "decree",
            "detail": "Referent clue 'kun' should yield decree type",
        })

        # Check 3: type_signature is constant
        r3 = self.compute({})
        checks.append({
            "name": "type_signature_constant",
            "passed": r3["type_signature"] == self.TYPE_SIGNATURE,
            "detail": "Type signature must always be the union type",
        })

        # Check 4: illocutionary force is a non-empty string
        checks.append({
            "name": "force_is_string",
            "passed": isinstance(r["illocutionary_force"], str) and len(r["illocutionary_force"]) > 0,
            "detail": "Illocutionary force must be a non-empty string",
        })

        # Check 5: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "التوبة" in self.islamic_source,
            "detail": "Surah Al-Tawba reference is declared",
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
            src = getattr(self, 'islamic_source', '')
            root = getattr(self, 'root_trilateral', getattr(self, 'root_code', ''))
            results = cc.search_arabic(root) if root else cc.search_arabic(src[:10])
            return {'search_results': results, 'root': root}
        except Exception:
            return {}
