#!/usr/bin/env python3
"""QiraatPronominalBindingScope: Pronoun binding scope logic across qira'at variants.

Qira'at variants sometimes involve differences in person, number, or gender of
pronouns (ta'/ya'/nun forms). This module models pronoun binding resolution —
finding the antecedent — across such variants using c-command and binding theory.
"""
from typing import Any, Dict, List, Optional
import math


class QiraatPronominalBindingScope:
    """Pronoun binding scope logic model for pronominal qira'at variants.

    Islamic source: اختلاف الضمائر في القراءات — النشر في القراءات العشر
    """

    model_id = "QSM-709"
    islamic_source = (
        "اختلاف الضمائر في القراءات — كالتاء والياء والنون في أفعال القراءات العشر "
        "— النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Default pronoun-to-person mapping
    _PERSON_MAP = {
        "1sg": "first_person_singular",
        "2sg": "second_person_singular",
        "3sg": "third_person_singular",
        "1pl": "first_person_plural",
        "3pl": "third_person_plural",
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Pronominal Binding Scope"
        self.framework = "Pronoun binding scope logic: referent resolution across qira'at variants"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Binding theory: Principle B — pronouns free in local domain",
            "C-command: A c-commands B iff every node dominating A dominates B",
            "Referent resolution: argmin binding_distance with c-command constraint",
            "Ambiguity: Shannon entropy H over candidate set",
            "Scope: index i => referent i in discourse model",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Binding: lambda x. R(pronoun, antecedent(x))",
            "C-command: A c-commands B iff every node dominating A dominates B",
            "Ambiguity = H(P(referent)) = -sum p_i * log(p_i)",
        ]

    def _entropy(self, probs: List[float]) -> float:
        """Shannon entropy in bits."""
        total = sum(probs)
        if total <= 0:
            return 0.0
        normalized = [p / total for p in probs]
        h = 0.0
        for p in normalized:
            if p > 0:
                h -= p * math.log2(p)
        return h

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute pronoun binding scope properties.

        Parameters
        ----------
        inputs:
            pronoun             : str       — "1sg", "2sg", "3sg", "1pl", "3pl"
            antecedent_candidates: list[str] — list of possible referents

        Returns
        -------
        dict with keys:
            resolved_referent: str   — the resolved antecedent
            binding_distance : int   — position index of resolved antecedent
            c_command        : bool  — whether c-command holds
            ambiguity_score  : float — Shannon entropy of referent distribution
        """
        pronoun: str = inputs.get("pronoun", "3sg")
        candidates: List[str] = list(inputs.get("antecedent_candidates", ["Allah"]))

        if not candidates:
            candidates = ["unknown"]

        # Uniform distribution over candidates (no prior information)
        n = len(candidates)
        probs = [1.0 / n] * n

        # Resolve to first candidate by default (nearest antecedent heuristic)
        resolved_referent = candidates[0]
        binding_distance = 0

        # C-command: True if single unambiguous antecedent
        c_command = (n == 1)

        # Ambiguity: entropy over candidate distribution
        ambiguity_score = self._entropy(probs)

        return {
            "resolved_referent": resolved_referent,
            "binding_distance": binding_distance,
            "c_command": c_command,
            "ambiguity_score": round(ambiguity_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: single candidate → zero ambiguity, c_command True
        r1 = self.compute({"pronoun": "3sg", "antecedent_candidates": ["Allah"]})
        checks.append({
            "name": "single_candidate_no_ambiguity",
            "passed": r1["ambiguity_score"] == 0.0 and r1["c_command"] is True,
            "detail": "Single antecedent candidate yields zero ambiguity and c-command",
        })

        # Check 2: multiple candidates → higher ambiguity, no c_command
        r2 = self.compute({"pronoun": "3sg", "antecedent_candidates": ["Allah", "Jibreel", "Maryam"]})
        checks.append({
            "name": "multiple_candidates_ambiguous",
            "passed": r2["ambiguity_score"] > 0.0 and r2["c_command"] is False,
            "detail": "Multiple candidates yield positive ambiguity",
        })

        # Check 3: ambiguity increases with more candidates
        r3 = self.compute({"pronoun": "3sg", "antecedent_candidates": ["A", "B"]})
        checks.append({
            "name": "ambiguity_monotone",
            "passed": r2["ambiguity_score"] > r3["ambiguity_score"],
            "detail": "Ambiguity increases with number of candidates",
        })

        # Check 4: resolved referent is first candidate
        checks.append({
            "name": "resolved_first_candidate",
            "passed": r2["resolved_referent"] == "Allah",
            "detail": "Nearest antecedent heuristic resolves to first candidate",
        })

        # Check 5: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "الضمائر" in self.islamic_source,
            "detail": "Islamic source references pronominal variation",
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
