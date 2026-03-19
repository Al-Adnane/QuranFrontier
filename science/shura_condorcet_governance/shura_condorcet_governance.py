#!/usr/bin/env python3
"""ShuraCondorcetGovernance: Condorcet voting model for Islamic consultative council.

Shura (شورى) is the Islamic principle of collective consultation. This module models
a shura council as a Condorcet voting system: each voter ranks m alternatives, and a
Condorcet winner is the option that beats every other in pairwise majority. When no
Condorcet winner exists (Condorcet paradox / Arrow's impossibility), Borda count is
used as a tiebreaker.
"""
from typing import Any, Dict, List, Optional, Tuple


class ShuraCondorcetGovernance:
    """Condorcet voting and Borda count for shura consultative decisions.

    Islamic source: Quran 42:38 (affairs by mutual consultation/shura),
    3:159 (consult them in affairs), 4:59 (obey those in authority among you).
    Arrow's impossibility theorem is noted as a formal limit of collective choice.
    """

    model_id = "QSM-529"
    islamic_source = "Quran 42:38 (shura); 3:159 (consult in affairs); 4:59 (obey authority)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Shura Condorcet Governance"
        self.framework = (
            "Condorcet voting, Borda count, Arrow's impossibility theorem, "
            "pairwise majority matrix, Condorcet paradox detection"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Pairwise matrix: M[i][j] = |{v : voter v prefers i over j}|",
            "Condorcet winner: M[w][j] > n/2 for all j ≠ w",
            "Borda score: B[i] = Σ_v (m - 1 - rank_v(i))",
            "Majority threshold: floor(n/2) + 1",
            "Condorcet paradox: cyclic majority (A > B > C > A)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Pairwise score M[i][j] = count(voters preferring i over j)",
            "Condorcet winner: M[w][j] > n/2 for all j≠w",
            "Borda score B[i] = Σ(position rank from bottom)",
            "Majority threshold = floor(n/2)+1",
            "Condorcet paradox detected if no Condorcet winner exists",
        ]

    def _build_pairwise_matrix(
        self, profiles: List[List[int]], n_alt: int
    ) -> List[List[int]]:
        """Build pairwise win-count matrix M[i][j]."""
        m = [[0] * n_alt for _ in range(n_alt)]
        for profile in profiles:
            # profile[k] = alternative at position k (0 = most preferred)
            rank_of = {alt: rank for rank, alt in enumerate(profile)}
            for i in range(n_alt):
                for j in range(n_alt):
                    if i != j and rank_of.get(i, n_alt) < rank_of.get(j, n_alt):
                        m[i][j] += 1
        return m

    def _find_condorcet_winner(
        self, matrix: List[List[int]], n_voters: int, n_alt: int
    ) -> Optional[int]:
        """Return the Condorcet winner index, or None if one does not exist."""
        threshold = n_voters / 2.0
        for i in range(n_alt):
            if all(matrix[i][j] > threshold for j in range(n_alt) if j != i):
                return i
        return None

    def _borda_scores(self, profiles: List[List[int]], n_alt: int) -> List[int]:
        """Compute Borda scores (higher is better)."""
        scores = [0] * n_alt
        for profile in profiles:
            for rank, alt in enumerate(profile):
                # Points = (m - 1) - rank (first place gets m-1 points)
                scores[alt] += (n_alt - 1 - rank)
        return scores

    def _detect_condorcet_cycle(
        self, matrix: List[List[int]], n_voters: int, n_alt: int
    ) -> List[Tuple[int, int, int]]:
        """Detect 3-way Condorcet cycles and return them."""
        threshold = n_voters / 2.0
        cycles = []
        for i in range(n_alt):
            for j in range(n_alt):
                if i == j:
                    continue
                if matrix[i][j] > threshold:
                    for k in range(n_alt):
                        if k == i or k == j:
                            continue
                        if matrix[j][k] > threshold and matrix[k][i] > threshold:
                            cycle = tuple(sorted([i, j, k]))
                            if cycle not in cycles:
                                cycles.append(cycle)
        return cycles

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run Condorcet / Borda analysis on voter preference profiles.

        Parameters
        ----------
        inputs:
            n_voters           : int             -- number of council members.
            n_alternatives     : int             -- number of options/candidates.
            preference_profiles: List[List[int]] -- each sub-list is one voter's
                                                    ranking (0-indexed alternatives,
                                                    listed most-to-least preferred).

        Returns
        -------
        dict with keys:
            pairwise_matrix    : M[i][j] = votes preferring i over j.
            condorcet_winner   : index of winner, or None.
            condorcet_paradox  : bool, True if no Condorcet winner.
            condorcet_cycles   : list of 3-way cycles detected.
            borda_scores       : Borda score per alternative.
            borda_winner       : alternative with highest Borda score.
            majority_threshold : votes needed for majority.
            shura_decision     : recommended choice (Condorcet if exists, else Borda).
        """
        n_voters: int = int(inputs.get("n_voters", 7))
        n_alt: int = int(inputs.get("n_alternatives", 3))
        profiles: List[List[int]] = list(inputs.get(
            "preference_profiles",
            [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0], [0, 1, 2]]
        ))

        # Validate and sanitise profiles
        valid_profiles = []
        for p in profiles:
            # Ensure it contains valid alternative indices
            alts = [int(a) for a in p if 0 <= int(a) < n_alt]
            # Fill missing alternatives
            seen = set(alts)
            for a in range(n_alt):
                if a not in seen:
                    alts.append(a)
            valid_profiles.append(alts[:n_alt])

        # Use only as many profiles as n_voters
        if len(valid_profiles) < n_voters:
            # Pad with default
            default = list(range(n_alt))
            valid_profiles += [default] * (n_voters - len(valid_profiles))
        valid_profiles = valid_profiles[:n_voters]

        matrix = self._build_pairwise_matrix(valid_profiles, n_alt)
        condorcet_winner = self._find_condorcet_winner(matrix, n_voters, n_alt)
        paradox = condorcet_winner is None
        cycles = self._detect_condorcet_cycle(matrix, n_voters, n_alt)
        borda = self._borda_scores(valid_profiles, n_alt)
        borda_winner = borda.index(max(borda))
        majority_threshold = n_voters // 2 + 1

        shura_decision = condorcet_winner if condorcet_winner is not None else borda_winner

        return {
            "pairwise_matrix": matrix,
            "condorcet_winner": condorcet_winner,
            "condorcet_paradox": paradox,
            "condorcet_cycles": cycles,
            "borda_scores": borda,
            "borda_winner": borda_winner,
            "majority_threshold": majority_threshold,
            "shura_decision": shura_decision,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Profile set that has a clear Condorcet winner (alternative 0)
        clear_profiles = [[0, 1, 2]] * 5 + [[1, 0, 2]] * 2
        r1 = self.compute({
            "n_voters": 7, "n_alternatives": 3,
            "preference_profiles": clear_profiles,
        })
        checks.append({
            "name": "condorcet_winner_detected",
            "passed": r1["condorcet_winner"] == 0,
            "detail": "Clear majority winner is correctly identified as Condorcet winner",
        })

        # Classic Condorcet cycle: A>B, B>C, C>A with 3 voters
        cycle_profiles = [[0, 1, 2], [1, 2, 0], [2, 0, 1]]
        r2 = self.compute({
            "n_voters": 3, "n_alternatives": 3,
            "preference_profiles": cycle_profiles,
        })
        checks.append({
            "name": "condorcet_paradox_detected",
            "passed": r2["condorcet_paradox"] is True,
            "detail": "Condorcet cycle (Arrow paradox) is detected",
        })

        # Borda scores have correct length
        checks.append({
            "name": "borda_scores_length",
            "passed": len(r1["borda_scores"]) == 3,
            "detail": "Borda scores have one entry per alternative",
        })

        # Majority threshold = floor(7/2)+1 = 4
        checks.append({
            "name": "majority_threshold",
            "passed": r1["majority_threshold"] == 4,
            "detail": "Majority threshold is floor(n/2)+1",
        })

        # Islamic source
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
