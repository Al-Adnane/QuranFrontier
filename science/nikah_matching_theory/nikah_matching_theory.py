#!/usr/bin/env python3
"""NikahMatchingTheory: Stable marriage matching grounded in Quranic marital harmony.

Nikah (نكاح) is the sacred covenant of marriage in Islam. This module models
the mutual-consent nature of Islamic marriage using the Gale-Shapley stable
matching algorithm, ensuring no couple would both prefer to be together over
their current match — a formal analogue of the Quranic principle of tranquility
and compassion (mawaddah wa rahmah).
"""
from typing import Any, Dict, List, Optional


class NikahMatchingTheory:
    """Stable matching model grounded in Gale-Shapley algorithm.

    Islamic source: Quran 30:21 — 'He created for you mates from your own kind
    that you may find comfort in them, and He placed between you affection and mercy.'
    """

    model_id = "QSM-256"
    islamic_source = "Quran 30:21 — 'He created for you mates from your own kind that you may find comfort in them'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Nikah Matching Theory"
        self.framework = "Gale-Shapley stable matching algorithm, mechanism design, cooperative game theory"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Preference profiles P_m and P_w for each man m and woman w",
            "Blocking pair (m,w): m prefers w over match(m) AND w prefers m over match(w)",
            "Stability condition: no blocking pair exists in the matching",
            "Social welfare: sum of rank satisfaction normalised by n²",
            "Gale-Shapley algorithm guarantees man-optimal stable matching",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Gale-Shapley: men propose in order of preference",
            "Stable if ∄ blocking pair (m,w)",
            "social_welfare = Σ(n - rank(match)) / n²",
            "nikah_score = is_stable * social_welfare",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run Gale-Shapley and return matching statistics.

        Parameters
        ----------
        inputs:
            men_prefs  : List[List[int]] — for each man, ordered list of woman indices (most preferred first).
            women_prefs: List[List[int]] — for each woman, ordered list of man indices.

        Returns
        -------
        dict with keys:
            matching        : Dict[str, int] — man index → woman index.
            is_stable       : bool — no blocking pair exists.
            n_blocking_pairs: int  — number of blocking pairs found.
            social_welfare  : float — mean rank satisfaction [0,1].
            nikah_score     : float — stability-weighted welfare.
            n_couples       : int   — number of matched pairs.
        """
        men_prefs: List[List[int]] = inputs.get(
            "men_prefs", [[1, 0, 2], [0, 2, 1], [2, 0, 1]]
        )
        women_prefs: List[List[int]] = inputs.get(
            "women_prefs", [[0, 1, 2], [2, 0, 1], [1, 2, 0]]
        )

        n = len(men_prefs)

        # Gale-Shapley (men-proposing)
        free_men = list(range(n))
        man_next_proposal = [0] * n
        woman_match: Dict[int, Optional[int]] = {w: None for w in range(n)}
        man_match: Dict[int, Optional[int]] = {m: None for m in range(n)}

        # Build women's preference rank lookup for O(1) comparison
        women_rank: List[Dict[int, int]] = []
        for w in range(n):
            women_rank.append({m: rank for rank, m in enumerate(women_prefs[w])})

        while free_men:
            m = free_men.pop(0)
            w = men_prefs[m][man_next_proposal[m]]
            man_next_proposal[m] += 1

            if woman_match[w] is None:
                woman_match[w] = m
                man_match[m] = w
            else:
                current = woman_match[w]
                if women_rank[w][m] < women_rank[w][current]:
                    # w prefers m over current — switch engagement
                    woman_match[w] = m
                    man_match[m] = w
                    man_match[current] = None
                    free_men.append(current)
                else:
                    # w keeps current; m stays free
                    free_men.append(m)

        matching = {m: man_match[m] for m in range(n)}

        # Check stability: count blocking pairs
        men_rank: List[Dict[int, int]] = []
        for m in range(n):
            men_rank.append({w: rank for rank, w in enumerate(men_prefs[m])})

        n_blocking_pairs = 0
        for m in range(n):
            for w in range(n):
                if matching[m] == w:
                    continue
                matched_w_for_m = matching[m]
                matched_m_for_w = woman_match[w]
                # m prefers w over his match
                m_prefers_w = men_rank[m][w] < men_rank[m][matched_w_for_m]
                # w prefers m over her match
                w_prefers_m = (
                    matched_m_for_w is None
                    or women_rank[w][m] < women_rank[w][matched_m_for_w]
                )
                if m_prefers_w and w_prefers_m:
                    n_blocking_pairs += 1

        is_stable = n_blocking_pairs == 0

        # Social welfare: mean of (1 - rank_m/n + 1 - rank_w/n) / 2
        welfare_sum = 0.0
        for m in range(n):
            w = matching[m]
            rank_m = men_rank[m][w]
            rank_w = women_rank[w][m]
            welfare_sum += (1.0 - rank_m / n + 1.0 - rank_w / n) / 2.0
        social_welfare = welfare_sum / n if n > 0 else 0.0

        nikah_score = social_welfare if is_stable else social_welfare * 0.5

        return {
            "matching": {str(m): matching[m] for m in range(n)},
            "is_stable": bool(is_stable),
            "n_blocking_pairs": n_blocking_pairs,
            "social_welfare": float(social_welfare),
            "nikah_score": float(nikah_score),
            "n_couples": n,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks using default 3×3 preferences."""
        checks = []

        result = self.compute({})

        checks.append({
            "name": "is_stable",
            "passed": result["is_stable"] is True,
            "detail": "Default 3×3 instance should yield a stable matching",
        })
        checks.append({
            "name": "no_blocking_pairs",
            "passed": result["n_blocking_pairs"] == 0,
            "detail": "Stable matching has zero blocking pairs",
        })
        checks.append({
            "name": "nikah_score_positive",
            "passed": result["nikah_score"] > 0,
            "detail": "Nikah score should be positive for a valid stable matching",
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
