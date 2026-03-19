#!/usr/bin/env python3
"""AlShuraConsensusVote: Voting theory inspired by Surah Al-Shura.

Surah Al-Shura (42:38) praises believers 'whose affairs are [decided by]
consultation among themselves (shura)'. This module implements Borda count
voting and Condorcet winner detection — the mathematical formalisation of
reaching collective consensus through ranked preferences.
"""
from typing import Any, Dict, List, Optional


class AlShuraConsensusVote:
    """Borda count voting with Condorcet analysis.

    Islamic source: Quran 42:38, 'whose affairs are [decided by] consultation
    among themselves'.
    """

    model_id = "QSM-342"
    islamic_source = "Quran 42:38 ('whose affairs are decided by consultation among themselves')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al Shura Consensus Vote"
        self.framework = "Voting theory, Borda count, Condorcet criterion"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Borda count: score(c) = Σ_v (n - rank_v(c))",
            "Condorcet winner: candidate beating all others pairwise",
            "Pairwise matrix: M[i][j] = number of voters preferring i over j",
            "Plurality: max Borda score wins",
            "Shura score: winner_borda / (total_possible + 1)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Borda_score(c) = Σ_v (n - rank_v(c))",
            "Condorcet: c* wins iff M[c*][j] > voters/2 for all j ≠ c*",
            "Max Borda = voters * (candidates - 1)",
            "shura_score = max_borda_score / max_possible_score",
            "Pairwise: M[i][j] = |{v : rank_v(i) < rank_v(j)}|",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run Borda count election and detect Condorcet winner.

        Parameters
        ----------
        inputs:
            voters     : int        — number of voters.
            candidates : int        — number of candidates.
            rankings   : List[List[int]] — each inner list is a voter's ranking
                         (0-indexed candidate IDs, best-first).

        Returns
        -------
        dict with keys: borda_scores, winner, condorcet_winner, shura_score.
        """
        voters: int = int(inputs.get("voters", 3))
        candidates: int = int(inputs.get("candidates", 3))
        rankings: List[List[int]] = inputs.get("rankings", [])

        candidates = max(1, candidates)
        voters = max(1, voters)

        # If no rankings provided, generate a default round-robin
        if not rankings:
            rankings = [list(range(candidates)) for _ in range(voters)]

        # Normalise: ensure each ranking has 'candidates' entries
        norm_rankings = []
        for r in rankings[:voters]:
            r = [int(x) for x in r]
            # Fill missing with remaining candidates in order
            seen = set(r)
            missing = [c for c in range(candidates) if c not in seen]
            r_full = r + missing
            norm_rankings.append(r_full[:candidates])

        # Borda scores
        borda = [0] * candidates
        for r in norm_rankings:
            for pos, cand in enumerate(r):
                if 0 <= cand < candidates:
                    borda[cand] += (candidates - 1 - pos)

        winner = borda.index(max(borda))

        # Condorcet winner detection via pairwise matrix
        pairwise = [[0] * candidates for _ in range(candidates)]
        for r in norm_rankings:
            for i in range(len(r)):
                for j in range(i + 1, len(r)):
                    ci, cj = r[i], r[j]
                    if 0 <= ci < candidates and 0 <= cj < candidates:
                        pairwise[ci][cj] += 1

        n_voters = len(norm_rankings)
        condorcet_winner = None
        for c in range(candidates):
            is_condorcet = all(
                pairwise[c][o] > n_voters / 2
                for o in range(candidates) if o != c
            )
            if is_condorcet:
                condorcet_winner = c
                break

        max_possible = n_voters * (candidates - 1)
        shura_score = borda[winner] / (max_possible + 1e-9)

        return {
            "borda_scores": borda,
            "winner": winner,
            "condorcet_winner": condorcet_winner,
            "shura_score": shura_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Two candidates, two voters who agree → clear Condorcet winner
        r = self.compute({
            "voters": 2, "candidates": 2,
            "rankings": [[0, 1], [0, 1]]
        })
        checks.append({
            "name": "borda_scores_length",
            "passed": len(r["borda_scores"]) == 2,
            "detail": "Borda scores array has one entry per candidate",
        })
        checks.append({
            "name": "winner_valid_index",
            "passed": 0 <= r["winner"] < 2,
            "detail": "Winner index is a valid candidate",
        })
        checks.append({
            "name": "condorcet_is_winner",
            "passed": r["condorcet_winner"] == 0,
            "detail": "Unanimous preference gives Condorcet winner",
        })
        checks.append({
            "name": "shura_score_range",
            "passed": 0.0 <= r["shura_score"] <= 1.0 + 1e-9,
            "detail": "Shura score in [0, 1]",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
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
