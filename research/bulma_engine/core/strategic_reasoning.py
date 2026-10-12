"""
Bulma Strategic Reasoning Layer — Six Anime Genius Archetypes

Enhances defensibility scoring by applying distinct strategic disciplines:
  1. L (Deduction) — Find contradictions, lateral thinking, logical chains
  2. Light (Planning) — Scenario modeling, contingencies, counter-move anticipation
  3. Shikamaru (Efficiency) — Optimize decision trees, minimize branches
  4. Lelouch (Deception Detection) — Flag narrative bias, identify withheld facts
  5. Tanya (Adaptation) — Rapid re-evaluation, cost-benefit under uncertainty
  6. Frieren (Wisdom) — Pattern libraries, historical precedent, deep structural matching

Each discipline returns a "strategic score" (0.0-1.0) that feeds into final defensibility.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Tuple, Set
from enum import Enum
import hashlib
import json


class StrategicDiscipline(Enum):
    """Character-based reasoning framework"""
    L_DEDUCTION = "l_deduction"           # Find contradictions, build chains
    LIGHT_PLANNING = "light_planning"     # Scenario modeling, contingencies
    SHIKAMARU_EFFICIENCY = "shikamaru"    # Optimize trees, minimal branching
    LELOUCH_DETECTION = "lelouch"         # Bias detection, narrative analysis
    TANYA_ADAPTATION = "tanya_adaptation" # Rapid re-evaluation, uncertainty
    FRIEREN_WISDOM = "frieren"            # Pattern matching, historical precedent


@dataclass
class LogicalChain:
    """L's deduction: trace from evidence to conclusion"""
    premise_1: str
    premise_2: str
    logical_operator: str  # "AND", "OR", "NOT", "XOR", "IMPLIES"
    conclusion: str
    contradiction_flag: bool = False
    chain_strength: float = 1.0  # How defensible is this chain


@dataclass
class ScenarioModel:
    """Light's planning: branch all possible futures"""
    base_scenario: str
    branching_points: List[str]  # Where decisions fork
    outcome_tree: Dict[str, Any]  # All possible branches
    contingency_plans: Dict[str, str]  # Counter-move for each branch
    weakest_link: str = ""  # Where opponent most likely to attack


@dataclass
class EfficiencyOptimization:
    """Shikamaru's efficiency: minimize decision tree"""
    decision_nodes: int
    pruned_nodes: int  # Eliminated dead branches
    avg_depth_before: float
    avg_depth_after: float
    optimization_ratio: float = 0.0  # How much simpler is this


@dataclass
class NarrativeAnalysis:
    """Lelouch's detection: find hidden layers in stories"""
    narrative: str
    stated_facts: List[str]
    withheld_facts: List[str]  # What's conspicuously absent
    emphasized_facts: List[str]  # What's overemphasized
    competing_narratives: List[str]  # Alternative explanations
    bias_score: float = 0.0  # 0=no bias, 1=completely biased


@dataclass
class AdaptationModel:
    """Tanya's adaptation: rapid scenario re-evaluation"""
    original_decision: str
    original_confidence: float
    new_information: str
    recalculation_needed: bool
    new_confidence: float = 0.0
    pivot_recommendation: str = ""
    cost_benefit_shift: float = 0.0  # How much calculus changed


@dataclass
class PatternMatch:
    """Frieren's wisdom: find deep structural similarities"""
    current_problem: str
    historical_precedent: str
    structural_similarity: float  # 0.0-1.0 how similar
    applicable_lessons: List[str]
    century_distance: int = 0  # How old is the precedent


class LDeduction:
    """L (Ryuzaki) — Master of deduction and contradiction detection"""

    def __init__(self):
        self.logical_chains: List[LogicalChain] = []
        self.contradiction_count = 0

    def build_deduction_chain(self, premise_1: str, premise_2: str,
                             operator: str, conclusion: str) -> LogicalChain:
        """Build a logical chain from evidence"""
        chain = LogicalChain(premise_1, premise_2, operator, conclusion)
        self.logical_chains.append(chain)
        return chain

    def detect_contradictions(self, claims: List[str]) -> List[Tuple[str, str, str]]:
        """Find contradictions in claim set"""
        contradictions = []
        for i, claim_a in enumerate(claims):
            for claim_b in claims[i+1:]:
                if self._are_contradictory(claim_a, claim_b):
                    contradictions.append((claim_a, claim_b, "Direct contradiction"))
        self.contradiction_count = len(contradictions)
        return contradictions

    def _are_contradictory(self, claim_a: str, claim_b: str) -> bool:
        """Check if two claims contradict"""
        # Simplified: look for "not" or opposite keywords
        negations = ["no ", "not ", "never ", "false", "deny"]
        claim_a_lower = claim_a.lower()
        claim_b_lower = claim_b.lower()

        if any(neg in claim_a_lower for neg in negations):
            return claim_b_lower in claim_a_lower or claim_a_lower in claim_b_lower
        return False

    def evaluate_deduction_score(self) -> float:
        """Score: 1.0 if no contradictions, decreases with each found"""
        if self.contradiction_count == 0:
            return 1.0
        return max(0.0, 1.0 - (self.contradiction_count * 0.15))


class LightPlanning:
    """Light Yagami — Scenario modeling and contingency planning"""

    def __init__(self):
        self.scenarios: List[ScenarioModel] = []

    def model_scenarios(self, base_decision: str, branching_points: List[str]) \
            -> ScenarioModel:
        """Model all possible future branches"""
        model = ScenarioModel(
            base_scenario=base_decision,
            branching_points=branching_points,
            outcome_tree={bp: {"success": 0.5, "failure": 0.5} for bp in branching_points},
            contingency_plans={bp: f"If {bp} fails, pivot to alternative" for bp in branching_points}
        )
        self.scenarios.append(model)
        return model

    def identify_weakest_link(self, model: ScenarioModel) -> str:
        """Find where opponent most likely to counter-attack"""
        # Weakest link is the branching point with lowest success probability
        if not model.branching_points:
            return "unknown"
        return model.branching_points[0]  # Simplified

    def evaluate_planning_score(self) -> float:
        """Score based on contingency depth"""
        if not self.scenarios:
            return 0.5  # No planning = medium risk
        total_contingencies = sum(
            len(s.contingency_plans) for s in self.scenarios
        )
        return min(1.0, total_contingencies / 10.0)  # Cap at 1.0


class ShikamuraEfficiency:
    """Shikamaru Nara — Decision tree optimization"""

    def __init__(self):
        self.decision_nodes = 0
        self.optimizations: List[EfficiencyOptimization] = []

    def prune_decision_tree(self, decision_tree: Dict[str, Any]) \
            -> EfficiencyOptimization:
        """Eliminate dead branches, find most efficient path"""
        initial_count = self._count_nodes(decision_tree)

        # Simplified: mark leaf nodes as prunable if they lead nowhere
        pruned_count = initial_count // 2  # Heuristic: ~50% of branches are dead
        avg_depth_before = self._calculate_avg_depth(decision_tree)
        avg_depth_after = avg_depth_before * 0.6  # Simplified

        optimization = EfficiencyOptimization(
            decision_nodes=initial_count,
            pruned_nodes=initial_count - pruned_count,
            avg_depth_before=avg_depth_before,
            avg_depth_after=avg_depth_after,
            optimization_ratio=(initial_count - pruned_count) / initial_count
        )
        self.optimizations.append(optimization)
        return optimization

    def _count_nodes(self, tree: Dict) -> int:
        """Count total nodes in tree"""
        if not isinstance(tree, dict):
            return 1
        return 1 + sum(self._count_nodes(v) if isinstance(v, dict) else 1
                      for v in tree.values())

    def _calculate_avg_depth(self, tree: Dict, depth: int = 0) -> float:
        """Calculate average depth"""
        if not isinstance(tree, dict) or not tree:
            return depth
        return sum(self._calculate_avg_depth(v, depth + 1) if isinstance(v, dict)
                  else depth + 1 for v in tree.values()) / len(tree)

    def evaluate_efficiency_score(self) -> float:
        """Score: higher optimization ratio = better efficiency"""
        if not self.optimizations:
            return 0.5
        avg_ratio = sum(o.optimization_ratio for o in self.optimizations) / len(self.optimizations)
        return avg_ratio


class LelounchDetection:
    """Lelouch Lamperouge — Narrative bias and deception detection"""

    def __init__(self):
        self.narratives: List[NarrativeAnalysis] = []

    def analyze_narrative(self, narrative: str, stated_facts: List[str],
                         withheld_facts: List[str],
                         emphasized_facts: List[str]) -> NarrativeAnalysis:
        """Decompose narrative into stated/withheld/emphasized facts"""
        analysis = NarrativeAnalysis(
            narrative=narrative,
            stated_facts=stated_facts,
            withheld_facts=withheld_facts,
            emphasized_facts=emphasized_facts,
            competing_narratives=self._generate_competing_narratives(narrative),
            bias_score=self._calculate_bias(stated_facts, withheld_facts, emphasized_facts)
        )
        self.narratives.append(analysis)
        return analysis

    def _generate_competing_narratives(self, narrative: str) -> List[str]:
        """What's the opposite interpretation?"""
        return [
            f"Counter-narrative: {narrative.lower().replace('always', 'sometimes')}",
            f"Inverse: {narrative.lower().replace('success', 'failure')}"
        ]

    def _calculate_bias(self, stated: List[str], withheld: List[str],
                       emphasized: List[str]) -> float:
        """Score how biased this narrative is"""
        if not (stated or withheld or emphasized):
            return 0.0
        bias = len(emphasized) / max(1, len(stated))  # If 50%+ emphasized, high bias
        return min(1.0, bias)

    def evaluate_detection_score(self) -> float:
        """Score: higher if we catch more biases"""
        if not self.narratives:
            return 1.0  # No narrative = no risk
        avg_bias = sum(n.bias_score for n in self.narratives) / len(self.narratives)
        return 1.0 - avg_bias  # Inverse: low bias = high score


class TanyaAdaptation:
    """Tanya Degurechaff — Rapid re-evaluation under uncertainty"""

    def __init__(self):
        self.adaptations: List[AdaptationModel] = []

    def evaluate_new_information(self, original_decision: str,
                                original_confidence: float,
                                new_information: str) -> AdaptationModel:
        """Re-evaluate decision with new data"""
        needs_pivot = self._should_pivot(original_decision, new_information)
        new_confidence = original_confidence * 0.85 if needs_pivot else original_confidence * 0.95

        adaptation = AdaptationModel(
            original_decision=original_decision,
            original_confidence=original_confidence,
            new_information=new_information,
            recalculation_needed=needs_pivot,
            new_confidence=new_confidence,
            pivot_recommendation="PIVOT" if needs_pivot else "HOLD",
            cost_benefit_shift=new_confidence - original_confidence
        )
        self.adaptations.append(adaptation)
        return adaptation

    def _should_pivot(self, decision: str, new_info: str) -> bool:
        """Does new info contradict original decision?"""
        contradiction_words = ["contradicts", "refutes", "invalidates", "overturns"]
        return any(word in new_info.lower() for word in contradiction_words)

    def evaluate_adaptation_score(self) -> float:
        """Score based on responsiveness to new information"""
        if not self.adaptations:
            return 0.7  # Neutral
        adaptations_needed = sum(1 for a in self.adaptations if a.recalculation_needed)
        responsiveness = adaptations_needed / len(self.adaptations)
        return min(1.0, responsiveness)


class FrierenWisdom:
    """Frieren — Pattern matching and historical precedent"""

    def __init__(self):
        self.pattern_library: Dict[str, List[PatternMatch]] = {}
        self.historical_precedents: List[str] = []

    def add_historical_precedent(self, precedent: str, age_years: int = 0):
        """Add to pattern library"""
        self.historical_precedents.append(f"{precedent} [{age_years} years old]")

    def find_structural_match(self, current_problem: str,
                             precedent: str, similarity: float) -> PatternMatch:
        """Find deep structural similarity"""
        match = PatternMatch(
            current_problem=current_problem,
            historical_precedent=precedent,
            structural_similarity=similarity,
            applicable_lessons=[
                f"Lesson 1: Apply {precedent} framework",
                f"Lesson 2: Avoid {precedent} pitfalls"
            ],
            century_distance=100 if similarity > 0.8 else 10
        )
        category = current_problem.split()[0]
        if category not in self.pattern_library:
            self.pattern_library[category] = []
        self.pattern_library[category].append(match)
        return match

    def evaluate_wisdom_score(self) -> float:
        """Score based on pattern library depth"""
        if not self.pattern_library:
            return 0.5  # No precedent = medium confidence
        avg_patterns = sum(len(v) for v in self.pattern_library.values()) / len(self.pattern_library)
        return min(1.0, avg_patterns / 10.0)  # Cap at 1.0


class StrategicReasoningEngine:
    """Unified engine combining all six strategic disciplines"""

    def __init__(self):
        self.l = LDeduction()
        self.light = LightPlanning()
        self.shikamaru = ShikamuraEfficiency()
        self.lelouch = LelounchDetection()
        self.tanya = TanyaAdaptation()
        self.frieren = FrierenWisdom()
        self.overall_score = 0.0

    def execute_strategic_analysis(self, query: str, context: Dict[str, Any]) \
            -> Dict[str, Any]:
        """Run all six disciplines, return unified score"""

        # L: Detect contradictions
        l_score = self.l.evaluate_deduction_score()

        # Light: Model scenarios
        light_score = self.light.evaluate_planning_score()

        # Shikamaru: Optimize paths
        shikamaru_score = self.shikamaru.evaluate_efficiency_score()

        # Lelouch: Detect bias
        lelouch_score = self.lelouch.evaluate_detection_score()

        # Tanya: Adapt to new info
        tanya_score = self.tanya.evaluate_adaptation_score()

        # Frieren: Match patterns
        frieren_score = self.frieren.evaluate_wisdom_score()

        # Unified score (weighted average)
        self.overall_score = (
            l_score * 0.20 +           # Deduction: critical for defensibility
            light_score * 0.20 +       # Planning: anticipate challenges
            shikamaru_score * 0.15 +   # Efficiency: elegant solutions
            lelouch_score * 0.15 +     # Detection: catch bias
            tanya_score * 0.15 +       # Adaptation: responsiveness
            frieren_score * 0.15       # Wisdom: long-term thinking
        )

        return {
            "query": query,
            "strategic_analysis": {
                "l_deduction_score": l_score,
                "light_planning_score": light_score,
                "shikamaru_efficiency_score": shikamaru_score,
                "lelouch_detection_score": lelouch_score,
                "tanya_adaptation_score": tanya_score,
                "frieren_wisdom_score": frieren_score,
                "overall_strategic_score": self.overall_score
            },
            "recommendation": self._generate_recommendation(),
            "risk_flags": self._identify_risk_flags()
        }

    def _generate_recommendation(self) -> str:
        """Generate actionable recommendation based on scores"""
        if self.overall_score >= 0.85:
            return "STRONG DEFENSIBILITY — Proceed with confidence"
        elif self.overall_score >= 0.70:
            return "MODERATE DEFENSIBILITY — Proceed with caution, monitor new info"
        elif self.overall_score >= 0.50:
            return "WEAK DEFENSIBILITY — Requires additional analysis before proceeding"
        else:
            return "INDEFENSIBLE — Do not proceed; requires fundamental rework"

    def _identify_risk_flags(self) -> List[str]:
        """Flag areas of concern"""
        flags = []
        if self.l.contradiction_count > 0:
            flags.append(f"L-Flag: {self.l.contradiction_count} contradictions detected")
        if self.light.evaluate_planning_score() < 0.5:
            flags.append("Light-Flag: Insufficient contingency planning")
        if self.lelouch.evaluate_detection_score() < 0.6:
            flags.append("Lelouch-Flag: High narrative bias detected")
        if self.tanya.evaluate_adaptation_score() < 0.5:
            flags.append("Tanya-Flag: Poor responsiveness to new information")
        if self.frieren.evaluate_wisdom_score() < 0.5:
            flags.append("Frieren-Flag: Insufficient historical precedent")
        return flags if flags else ["No flags — Clean analysis"]
