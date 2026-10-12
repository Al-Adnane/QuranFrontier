"""Frontier-model candidate generators for MCTS proof search.

Design: frontier LLMs (Anthropic/OpenAI, via env keys) propose candidate
actions; the EXACT oracle scores them; Lean certifies the winner. The model
never validates — it only suggests. Every proposal is HEURISTIC until the
Lean gate. Any backend failure degrades to the offline heuristic expander,
labeled as such. No keys required for tests (StubGenerator).
"""
from __future__ import annotations
import json
import os
import re
from typing import Callable, Dict, List, Optional, Tuple

Action = Tuple[str, float]


class StubGenerator:
    """Deterministic offline stand-in (tests, no network)."""

    def __init__(self, actions: List[Action]):
        self._actions = actions

    def propose(self, state: str, n: int = 4) -> List[Action]:
        return self._actions[:n]


def _extract_ints(text: str) -> List[int]:
    return [int(x) for x in re.findall(r"-?\d+", text)]


class AnthropicGenerator:
    """Candidate proposer via Anthropic API (needs ANTHROPIC_API_KEY)."""

    def __init__(self, model: str = "claude-opus-4-6", timeout: int = 60):
        self.model = model
        self.timeout = timeout

    def propose(self, state: str, n: int = 4) -> List[Action]:
        import anthropic  # lazy: SDK optional at import time

        client = anthropic.Anthropic(timeout=self.timeout)
        msg = client.messages.create(
            model=self.model,
            max_tokens=300,
            messages=[{"role": "user", "content": (
                "You assist extremal combinatorics search. "
                f"Current state: {state}. "
                f"Propose {n} distinct next candidate actions as bare integers "
                "(alpha values in [1800,2000] for 'alpha:*' states; "
                "subset element to toggle in [0,7] for 'subset:*' states). "
                "Reply with ONLY a JSON list of integers.")}])
        ints = _extract_ints(msg.content[0].text)[:n]
        return [(f"llm:{i}", 0.6) for i in ints]


class OpenAIGenerator:
    """Candidate proposer via OpenAI API (needs OPENAI_API_KEY)."""

    def __init__(self, model: str = "gpt-5", timeout: int = 60):
        self.model = model
        self.timeout = timeout

    def propose(self, state: str, n: int = 4) -> List[Action]:
        import openai  # lazy

        client = openai.OpenAI(timeout=self.timeout)
        resp = client.chat.completions.create(
            model=self.model,
            max_tokens=300,
            messages=[{"role": "user", "content": (
                "You assist extremal combinatorics search. "
                f"Current state: {state}. "
                f"Propose {n} distinct next candidate actions as bare integers. "
                "Reply with ONLY a JSON list of integers.")}])
        ints = _extract_ints(resp.choices[0].message.content or "")[:n]
        return [(f"llm:{i}", 0.6) for i in ints]


def auto_generator() -> Tuple[object, str]:
    """Pick best available backend. Returns (generator_or_None, backend_name)."""
    if os.environ.get("ANTHROPIC_API_KEY"):
        return AnthropicGenerator(), "anthropic"
    if os.environ.get("OPENAI_API_KEY"):
        return OpenAIGenerator(), "openai"
    return None, "offline"


def llm_expand_gap(fallback=None, n: int = 4):
    """MCTS expand_fn over gap alphas, LLM-first with heuristic fallback."""
    from .lean_search import expand_candidates

    def fn(state: str) -> List[Action]:
        gen, backend = auto_generator()
        if gen is not None:
            try:
                acts = gen.propose(state, n)
                out = []
                for tag, prior in acts:
                    a = int(tag.split(":")[1])
                    if 1800 <= a <= 2000:
                        out.append((f"alpha:{a}", prior))
                if out:
                    return out
            except Exception:
                pass
        base = expand_candidates(state)
        return [(a, p * 0.9) for a, p in base]  # fallback, discounted prior
    fn.backend = "llm-or-heuristic-fallback"  # type: ignore
    return fn


def llm_expand_subset(n: int, width: int = 4):
    """MCTS expand_fn over AP-free subsets, LLM-first with heuristic fallback."""
    from .lean_search import expand_subsets, _parse_subset

    heuristic = expand_subsets(n)

    def fn(state: str) -> List[Action]:
        cur = _parse_subset(state)
        gen, backend = auto_generator()
        if gen is not None:
            try:
                acts = gen.propose(state, width)
                out = []
                for tag, prior in acts:
                    x = int(tag.split(":")[1])
                    if 0 <= x < n and x not in cur:
                        out.append((f"subset:{','.join(map(str, sorted(cur | {x})))}",
                                    prior))
                if out:
                    return out
            except Exception:
                pass
        return heuristic(state)
    fn.backend = "llm-or-heuristic-fallback"  # type: ignore
    return fn
