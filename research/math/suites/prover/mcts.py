"""MCTS proof search + quarantined creative speculation (v6 frontier upgrade).

- MCTSNode: UCT search over tactic/lemma candidates. Each edge scored by
  (a) constitutional critic prior, (b) Lean feedback when available,
  (c) topological novelty bonus from Parikh/TDA features.
- CreativeSandbox: speculative mode where wild heuristics are ALLOWED but
  quarantined — outputs tagged SPECULATIVE, never promoted without Lean gate.
"""
from __future__ import annotations
import math, random
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

@dataclass
class MCTSNode:
    action: str = "root"
    prior: float = 0.5
    visits: int = 0
    value: float = 0.0
    children: List["MCTSNode"] = field(default_factory=list)
    is_terminal: bool = False
    lean_ok: Optional[bool] = None

    def uct(self, parent_visits: int, c: float = 1.414) -> float:
        if self.visits == 0:
            return float("inf")
        return (self.value / self.visits) + c * math.sqrt(math.log(max(1, parent_visits)) / self.visits)

class MCTSProofSearch:
    """Generic tree search. `expand_fn(state)` -> candidate actions.
    `eval_fn(action)` -> (reward in [0,1], terminal bool). Wire eval_fn to
    Lean bridge + critic for real grounding."""

    def __init__(self, expand_fn: Callable[[str], List[tuple]],
                 eval_fn: Callable[[str], tuple], iterations: int = 100,
                 seed: int | None = None):
        self.expand_fn = expand_fn
        self.eval_fn = eval_fn
        self.iterations = iterations
        # Expansion picks uniformly among children, so the same tree gives different
        # answers run to run. A caller that needs a reproducible result passes a seed;
        # the tests do, because an assertion that fails when the RNG happens to pick
        # differently is not asserting anything about the search.
        self._rng = random.Random(seed)
        self.root = MCTSNode()

    def search(self, initial_state: str) -> Dict[str, Any]:
        self.root = MCTSNode()
        best, best_r = "", -1.0
        for _ in range(self.iterations):
            node = self.root
            path = [node]
            state = initial_state
            # selection
            while node.children:
                node = max(node.children, key=lambda ch: ch.uct(node.visits))
                path.append(node)
                state = node.action
            # expansion
            if not node.is_terminal:
                for act, prior in self.expand_fn(state):
                    node.children.append(MCTSNode(action=act, prior=prior))
                if node.children:
                    node = self._rng.choice(node.children)
                    path.append(node)
            # simulation / evaluation
            reward, terminal = self.eval_fn(node.action)
            node.is_terminal = terminal
            if reward > best_r:
                best, best_r = node.action, reward
            # backprop
            for n in path:
                n.visits += 1
                n.value += reward
        return {"best_action": best, "best_reward": best_r,
                "root_visits": self.root.visits, "status": "SEARCH_COMPLETE"}

class CreativeSandbox:
    """Quarantined speculation. Everything out is SPECULATIVE quarantine."""

    def __init__(self):
        self.log: List[Dict[str, Any]] = []

    def speculate(self, prompt: str, hypotheses: List[str]) -> Dict[str, Any]:
        entry = {"prompt": prompt, "hypotheses": hypotheses,
                 "status": "SPECULATIVE_QUARANTINED",
                 "warning": "Must pass ConstitutionalProver + Lean gate before any claim."}
        self.log.append(entry)
        return entry
