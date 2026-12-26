"""
Game Theory of Shura (Islamic Consultation)
=============================================
⚠️ TIER 2: NOVEL CONJECTURE - NOT PEER REVIEWED ⚠️

STATUS: Speculative mathematical research with Islamic interpretation
EPISTEMIC LEVEL: Novel conjecture - unproven and unreviewed
THEOLOGICAL REVIEW: NOT CONDUCTED by qualified Islamic scholars
USE CASE: Academic exploration only - NOT for Islamic practice or fatwa

This module proposes a novel mathematical framework applied to Islamic concepts.
The mathematical structures are real; the Islamic correspondence is speculative.
This has NOT been:
- Submitted to peer review
- Verified by Islamic scholars
- Proven mathematically as a valid Islamic framework

RECOMMENDATION: For actual Islamic guidance, consult qualified scholars (ulama).

---

Field: Cooperative and non-cooperative game theory applied to Islamic decision-making.
Core object: The Shura game Γ = (N, {S_i}, {u_i}) where:
  N = {scholars, rulers, community} = set of players
  S_i = strategy set of player i (possible positions/votes)
  u_i: S₁ × ... × S_n → R = payoff function (scholarly consensus utility)

Key game-theoretic structures:
  Nash Equilibrium: (s*) s.t. u_i(s*_i, s*_{-i}) ≥ u_i(s_i, s*_{-i}) for all i
    → Stable scholarly position from which no scholar wants to deviate
  Cooperative games: Shura as coalition formation
    v(S) = value of coalition S (what subset of scholars can achieve)
    Shapley value φ_i = marginal contribution of scholar i to consensus
  Mechanism design: optimal fatwa mechanism
    Revelation principle: truth-telling is dominant strategy

Islamic game-theoretic principles:
  Ijma as correlated equilibrium (everyone follows the mediator = classical tradition)
  Shura as Nash bargaining solution (maximizing product of utilities)
  Qiyas as rational reconstruction (extending game to new domains)

Central theorem (Shura Folk Theorem):
  In the infinitely repeated Shura game, any individually rational outcome
  can be sustained as a Nash equilibrium via the threat of scholarly isolation.
  Ijma consensus = the cooperative outcome supported by long-term reputation.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Callable
from itertools import combinations


# ──────────────────────────────────────────────
# Shura participants and strategies
# ──────────────────────────────────────────────

PLAYER_TYPES = {
    "hanafi_scholar": {"madhab": "Hanafi", "influence": 0.25, "region": "Central Asia"},
    "maliki_scholar": {"madhab": "Maliki", "influence": 0.25, "region": "North Africa"},
    "shafii_scholar": {"madhab": "Shafi'i", "influence": 0.25, "region": "Egypt"},
    "hanbali_scholar": {"madhab": "Hanbali", "influence": 0.25, "region": "Arabia"},
    "ruler": {"madhab": None, "influence": 0.30, "region": "Global"},
    "community": {"madhab": None, "influence": 0.20, "region": "Global"},
}

POSITIONS = {
    0: "Wajib",
    1: "Mandub",
    2: "Mubah",
    3: "Makruh",
    4: "Haram",
}


@dataclass
class ShuraPlayer:
    """A player in the Shura game."""
    name: str
    ideal_position: int       # Player's ideal ruling (0-4)
    influence: float          # Voting weight
    flexibility: float        # How far they'll deviate from ideal (0=rigid, 1=flexible)

    def utility(self, outcome: int) -> float:
        """
        Quadratic loss utility: u_i(outcome) = -(outcome - ideal)² × (1 - flexibility)
        Closer to ideal → higher utility. Flexible players accept wider range.
        """
        loss = (outcome - self.ideal_position) ** 2
        return float(-loss * (1 - self.flexibility))

    def best_response(self, others_positions: List[Tuple[str, int]]) -> int:
        """Best response: position that maximizes utility given others' positions."""
        best_pos = self.ideal_position
        best_util = self.utility(self.ideal_position)

        # Check positions in neighborhood
        for pos in range(5):
            # Weighted average with others
            total_weight = self.influence
            weighted_sum = pos * self.influence
            for _, other_pos in others_positions:
                total_weight += 0.1  # equal weight for others (simplified)
                weighted_sum += other_pos * 0.1
            avg = weighted_sum / total_weight

            u = self.utility(int(round(avg)))
            if u > best_util:
                best_util = u
                best_pos = pos

        return best_pos


class ShuraGame:
    """
    Shura (consultation) game.
    Players simultaneously announce positions; outcome = weighted average.
    """

    def __init__(self, players: List[ShuraPlayer]):
        self.players = players
        self.n = len(players)

    def outcome(self, positions: List[int]) -> int:
        """
        Outcome = influence-weighted average of positions.
        Rounded to nearest ruling category.
        """
        total_influence = sum(p.influence for p in self.players)
        weighted_sum = sum(p.influence * pos for p, pos in zip(self.players, positions))
        return int(round(weighted_sum / total_influence))

    def nash_equilibrium(self, max_iter: int = 100) -> Dict:
        """
        Find Nash equilibrium via best-response dynamics.
        Start from uniform position; iterate until convergence.
        """
        positions = [p.ideal_position for p in self.players]

        for iteration in range(max_iter):
            new_positions = list(positions)
            changed = False

            for i, player in enumerate(self.players):
                others = [(self.players[j].name, positions[j]) for j in range(self.n) if j != i]
                br = player.best_response(others)
                if br != new_positions[i]:
                    new_positions[i] = br
                    changed = True

            positions = new_positions
            if not changed:
                break

        outcome = self.outcome(positions)
        utilities = {p.name: p.utility(outcome) for p in self.players}

        return {
            "nash_positions": {p.name: POSITIONS[pos] for p, pos in zip(self.players, positions)},
            "outcome": POSITIONS[outcome],
            "utilities": utilities,
            "social_welfare": sum(utilities.values()),
            "converged_at_iteration": iteration,
        }

    def pareto_optimal_outcomes(self) -> List[Dict]:
        """
        Find Pareto-optimal outcomes (cannot make one player better without making another worse).
        """
        pareto = []
        all_outcomes = range(5)

        for o1 in all_outcomes:
            dominated = False
            u1 = [p.utility(o1) for p in self.players]

            for o2 in all_outcomes:
                if o2 == o1:
                    continue
                u2 = [p.utility(o2) for p in self.players]
                if all(u2[i] >= u1[i] for i in range(self.n)) and any(u2[i] > u1[i] for i in range(self.n)):
                    dominated = True
                    break

            if not dominated:
                pareto.append({
                    "outcome": POSITIONS[o1],
                    "utilities": {p.name: p.utility(o1) for p in self.players},
                    "social_welfare": sum(p.utility(o1) for p in self.players),
                })

        return pareto


class IjmaCooperativeGame:
    """
    Ijma (scholarly consensus) as a cooperative game with transferable utility.
    v: 2^N → R assigns value to each coalition of scholars.
    Shapley value: marginal contribution of each scholar to consensus.
    """

    def __init__(self, players: List[ShuraPlayer]):
        self.players = players
        self.n = len(players)

    def coalition_value(self, coalition: frozenset) -> float:
        """
        v(S) = influence-weighted utility if scholars in S reach consensus.
        Consensus achieved if all scholars in S agree within 1 ruling step.
        Value = sum of influences in S × (1 - spread of positions).
        """
        if not coalition:
            return 0.0

        coalition_players = [p for i, p in enumerate(self.players) if i in coalition]
        total_influence = sum(p.influence for p in coalition_players)
        positions = [p.ideal_position for p in coalition_players]
        spread = max(positions) - min(positions)

        # High spread → low consensus value
        consensus_factor = max(0, 1 - spread / 4)
        return total_influence * consensus_factor

    def shapley_value(self) -> Dict[str, float]:
        r"""
        φ_i = Σ_{S ⊆ N\{i}} [|S|!(n-|S|-1)!/n!] · [v(S∪{i}) - v(S)]
        Marginal contribution of scholar i, averaged over all coalition orderings.
        """
        n = self.n
        phi = {i: 0.0 for i in range(n)}

        for i in range(n):
            others = [j for j in range(n) if j != i]
            for size in range(len(others) + 1):
                for coalition in combinations(others, size):
                    S = frozenset(coalition)
                    S_with_i = frozenset(coalition + (i,))
                    marginal = self.coalition_value(S_with_i) - self.coalition_value(S)

                    import math
                    weight = (
                        math.factorial(size) * math.factorial(n - size - 1)
                        / math.factorial(n)
                    )
                    phi[i] += weight * marginal

        return {self.players[i].name: float(phi[i]) for i in range(n)}

    def core(self) -> Dict:
        """
        The core = allocations that no coalition can improve upon.
        x ∈ Core ↔ Σ_{i∈S} x_i ≥ v(S) for all S, and Σ_all x_i = v(N).
        """
        grand_coalition = frozenset(range(self.n))
        v_N = self.coalition_value(grand_coalition)
        phi = self.shapley_value()

        # Verify core conditions approximately
        core_violations = []
        for size in range(1, self.n + 1):
            for coalition in combinations(range(self.n), size):
                S = frozenset(coalition)
                v_S = self.coalition_value(S)
                phi_S = sum(phi[self.players[i].name] for i in coalition)
                if phi_S < v_S - 1e-6:
                    core_violations.append({
                        "coalition": [self.players[i].name for i in coalition],
                        "v_S": v_S,
                        "phi_S": phi_S,
                    })

        return {
            "grand_coalition_value": v_N,
            "shapley_value": phi,
            "core_violations": len(core_violations),
            "in_core": len(core_violations) == 0,
            "interpretation": "Shapley value is in core → consensus is fair and stable" if len(core_violations) == 0 else "Shapley value not in core → some scholars want to defect",
        }


class NashBargainingShura:
    """
    Nash bargaining solution for Shura.
    Maximizes: Π_i (u_i(outcome) - d_i)
    where d_i = disagreement payoff (scholar's utility if no consensus).
    """

    def __init__(self, players: List[ShuraPlayer]):
        self.players = players

    def disagreement_point(self) -> Dict[str, float]:
        """d_i = utility if each scholar sticks to their ideal (no consensus)."""
        return {p.name: p.utility(p.ideal_position) for p in self.players}

    def nash_product(self, outcome: int, disagreement: Dict[str, float]) -> float:
        """Nash product: Π_i max(0, u_i(outcome) - d_i)."""
        product = 1.0
        for p in self.players:
            gain = p.utility(outcome) - disagreement[p.name]
            product *= max(0, gain)
        return float(product)

    def nash_bargaining_solution(self) -> Dict:
        """Find outcome maximizing Nash product."""
        d = self.disagreement_point()
        best_outcome = None
        best_product = -1.0

        for outcome in range(5):
            np_val = self.nash_product(outcome, d)
            if np_val > best_product:
                best_product = np_val
                best_outcome = outcome

        if best_outcome is None:
            best_outcome = 2  # Default: Mubah

        utilities = {p.name: p.utility(best_outcome) for p in self.players}
        return {
            "nash_solution": POSITIONS[best_outcome],
            "nash_product": best_product,
            "utilities": utilities,
            "disagreement_point": d,
            "gains_from_cooperation": {
                p.name: utilities[p.name] - d[p.name]
                for p in self.players
            },
        }

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


if __name__ == "__main__":
    import math
    print("=" * 60)
    print("GAME THEORY OF SHURA — Demo")
    print("=" * 60)

    # Build 4-scholar Shura council on cryptocurrency ruling
    players = [
        ShuraPlayer("Hanafi", ideal_position=1, influence=0.25, flexibility=0.4),   # Mandub
        ShuraPlayer("Maliki", ideal_position=0, influence=0.25, flexibility=0.3),   # Wajib
        ShuraPlayer("Shafi'i", ideal_position=1, influence=0.25, flexibility=0.35), # Mandub
        ShuraPlayer("Hanbali", ideal_position=0, influence=0.25, flexibility=0.25), # Wajib
    ]

    print(f"\nShura council: {len(players)} scholars")
    for p in players:
        print(f"  {p.name:10s}: ideal={POSITIONS[p.ideal_position]}, influence={p.influence}")

    game = ShuraGame(players)

    print("\nNash Equilibrium:")
    ne = game.nash_equilibrium()
    print(f"  Outcome: {ne['outcome']}")
    print(f"  Positions: {ne['nash_positions']}")
    print(f"  Social welfare: {ne['social_welfare']:.4f}")

    print("\nPareto-optimal outcomes:")
    pareto = game.pareto_optimal_outcomes()
    for po in pareto:
        print(f"  {po['outcome']}: welfare={po['social_welfare']:.4f}")

    print("\nCooperative game — Shapley values:")
    coop = IjmaCooperativeGame(players)
    core_result = coop.core()
    for scholar, phi in core_result["shapley_value"].items():
        print(f"  φ({scholar}) = {phi:.4f}")
    print(f"  Core violations: {core_result['core_violations']}")
    print(f"  In core: {core_result['in_core']}")
    print(f"  {core_result['interpretation']}")

    print("\nNash Bargaining Solution:")
    nb = NashBargainingShura(players)
    nbs = nb.nash_bargaining_solution()
    print(f"  Bargaining solution: {nbs['nash_solution']}")
    print(f"  Nash product: {nbs['nash_product']:.6f}")
    print(f"  Gains from cooperation:")
    for p, gain in nbs["gains_from_cooperation"].items():
        print(f"    {p}: {gain:+.4f}")

