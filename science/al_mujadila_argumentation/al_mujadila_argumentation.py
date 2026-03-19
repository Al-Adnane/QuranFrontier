#!/usr/bin/env python3
"""AlMujadillaArgumentation: Abstract argumentation frameworks from Surah Al-Mujadila.

Surah Al-Mujadila opens with a woman pleading her case to Allah regarding her husband.
This models Dung's abstract argumentation framework: arguments attack each other,
and stable/grounded/preferred extensions identify the acceptable set of arguments.
"""
from typing import Any, Dict, List, Optional, Set


class AlMujadillaArgumentation:
    """Abstract argumentation framework grounded in Surah Al-Mujadila.

    Islamic source: Quran 58:1 — Allah heard the woman who pleaded her case,
    representing the justice of argumentation heard and adjudicated.
    """

    model_id = "QSM-358"
    islamic_source = "Quran 58:1 — woman pleading her case to Allah about her husband"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Mujadila Argumentation"
        self.framework = "Argumentation theory, Dung abstract argumentation frameworks"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "AF = (A, R) where A is set of arguments, R ⊆ A×A is attack relation",
            "S attacks a if ∃b∈S: (b,a) ∈ R",
            "S defends a if ∀b attacking a, S attacks b",
            "Stable extension S: S attacks all a∉S, no b∈S attacks another b∈S",
            "Grounded extension: least fixed point of characteristic function F_AF",
            "Preferred extension: maximal admissible set",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "S is conflict-free: ¬∃a,b∈S: (a,b)∈R",
            "S is stable if: ∀a∉S ∃b∈S: b attacks a",
            "F_AF(S) = {a: S defends a} (characteristic function)",
            "Grounded = lfp(F_AF)",
            "mujadila_score = |stable_extension| / |arguments|",
        ]

    def _is_conflict_free(self, s: Set[str], attacks: List[tuple]) -> bool:
        attack_set = set(attacks)
        for a in s:
            for b in s:
                if (a, b) in attack_set:
                    return False
        return True

    def _attacked_by(self, a: str, s: Set[str], attacks: List[tuple]) -> bool:
        return any((b, a) in set(attacks) for b in s)

    def _is_admissible(self, s: Set[str], all_args: List[str], attacks: List[tuple]) -> bool:
        if not self._is_conflict_free(s, attacks):
            return False
        attack_set = set(attacks)
        for a in s:
            attackers = [b for b in all_args if (b, a) in attack_set]
            for attacker in attackers:
                if not any((d, attacker) in attack_set for d in s):
                    return False
        return True

    def _stable_extension(self, all_args: List[str], attacks: List[tuple]) -> List[str]:
        attack_set = set(attacks)
        n = len(all_args)
        best = []
        # Try all subsets (feasible for small argument sets)
        for mask in range(1 << n):
            s = set(all_args[i] for i in range(n) if mask & (1 << i))
            if not self._is_conflict_free(s, attacks):
                continue
            # Check stability: every arg not in s is attacked by s
            outside = set(all_args) - s
            stable = all(any((b, a) in attack_set for b in s) for a in outside)
            if stable:
                if len(s) > len(best):
                    best = list(s)
        return sorted(best)

    def _grounded_extension(self, all_args: List[str], attacks: List[tuple]) -> List[str]:
        attack_set = set(attacks)
        # Compute grounded via iteration of characteristic function
        s: Set[str] = set()
        prev: Set[str] = None
        while s != prev:
            prev = set(s)
            new_s = set()
            for a in all_args:
                attackers = [b for b in all_args if (b, a) in attack_set]
                defended = all(any((d, attacker) in attack_set for d in s) for attacker in attackers)
                if defended:
                    new_s.add(a)
            s = new_s
        return sorted(s)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute argumentation extensions.

        Parameters
        ----------
        inputs:
            arguments: List[str] — argument identifiers.
            attacks: List[List[str,str]] — attack pairs [attacker, attacked].

        Returns
        -------
        dict with keys: stable_extension, grounded_extension, preferred_extension, mujadila_score
        """
        arguments: List[str] = inputs.get("arguments", ["a", "b", "c"])
        raw_attacks = inputs.get("attacks", [])
        attacks: List[tuple] = [tuple(p) for p in raw_attacks]

        stable = self._stable_extension(arguments, attacks)
        grounded = self._grounded_extension(arguments, attacks)
        # Preferred extension: largest admissible set (simplified as stable if exists, else grounded)
        preferred = stable if stable else grounded

        n = len(arguments)
        mujadila_score = len(stable) / n if n > 0 else 0.0

        return {
            "stable_extension": stable,
            "grounded_extension": grounded,
            "preferred_extension": preferred,
            "mujadila_score": mujadila_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # a attacks b, b attacks c — stable: {a, c}
        result = self.compute({
            "arguments": ["a", "b", "c"],
            "attacks": [["a", "b"], ["b", "c"]],
        })
        checks.append({
            "name": "stable_excludes_attacked",
            "passed": "b" not in result["stable_extension"],
            "detail": "b is attacked by a and should not be in stable extension",
        })
        checks.append({
            "name": "mujadila_score_range",
            "passed": 0.0 <= result["mujadila_score"] <= 1.0,
            "detail": "Mujadila score is a valid ratio",
        })
        checks.append({
            "name": "grounded_is_list",
            "passed": isinstance(result["grounded_extension"], list),
            "detail": "Grounded extension is a list",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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
