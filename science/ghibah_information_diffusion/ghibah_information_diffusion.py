#!/usr/bin/env python3
"""GhibahInformationDiffusion: Backbiting as negative information diffusion.

Ghibah (غيبة) — backbiting — is modelled using the Maki-Thompson rumor
spreading model (SIR-like). Spreaders (S→I with rate λ) infect ignorant
nodes, and spreaders transition to stiflers (I→R with rate μ) upon meeting
other spreaders. The Quranic condemnation of backbiting is captured by the
social harm metric (fraction eventually exposed).
"""
import random
from typing import Any, Dict, List, Optional


class GhibahInformationDiffusion:
    """Rumor spreading model of backbiting social harm.

    Islamic source: Quran 49:12 — 'Do not backbite (yaghtab) one another —
    would any of you like to eat the flesh of his dead brother?'
    """

    model_id = "QSM-444"
    islamic_source = (
        "Quran 49:12 — 'Do not backbite — would any of you like to eat the "
        "flesh of his dead brother?'"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ghibah Information Diffusion"
        self.framework = "Negative information diffusion, SIR-like rumor spreading"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Maki-Thompson rumor model: S (ignorant), I (spreader), R (stifler)",
            "S → I: rate λ per S-I contact",
            "I → R: rate μ per I-I contact",
            "dI/dt = λSI - μI²  (mean field approximation)",
            "Ghibah score: γ = (N - final_ignorant) / N",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dI/dt = λSI - μI²  (spreader dynamics)",
            "dS/dt = -λSI  (ignorant depletion)",
            "dR/dt = μI²  (stifler accumulation)",
            "R_∞ = 1 - S_∞  (final reach)",
            "ghibah_score = R_∞ = fraction who heard the backbiting",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate rumor spreading (backbiting diffusion).

        Parameters
        ----------
        inputs:
            n_nodes          : int — population size
            initial_spreaders: int — initial backbiters
            spread_rate      : float λ — S→I rate
            forget_rate      : float μ — I→R rate
            n_steps          : int — simulation steps
            seed             : int

        Returns
        -------
        dict with keys:
            final_ignorant  : int
            final_spreader  : int
            final_stifler   : int
            diffusion_score : float — fraction infected
            ghibah_score    : float
        """
        n_nodes: int = int(inputs.get("n_nodes", 50))
        initial_spreaders: int = int(inputs.get("initial_spreaders", 2))
        lam: float = float(inputs.get("spread_rate", 0.3))
        mu: float = float(inputs.get("forget_rate", 0.1))
        n_steps: int = int(inputs.get("n_steps", 30))
        seed: int = int(inputs.get("seed", 42))

        n_nodes = max(2, n_nodes)
        initial_spreaders = max(1, min(initial_spreaders, n_nodes - 1))
        lam = max(0.0, lam)
        mu = max(0.0, mu)
        n_steps = max(1, n_steps)

        rng = random.Random(seed)

        # State: 0=ignorant(S), 1=spreader(I), 2=stifler(R)
        states = [0] * n_nodes
        spreader_indices = rng.sample(range(n_nodes), initial_spreaders)
        for idx in spreader_indices:
            states[idx] = 1

        for _ in range(n_steps):
            new_states = list(states)
            spreaders = [i for i, s in enumerate(states) if s == 1]
            if not spreaders:
                break

            for sp in spreaders:
                # Meet a random other node
                contact = rng.randint(0, n_nodes - 1)
                if contact == sp:
                    contact = (sp + 1) % n_nodes
                contact_state = states[contact]

                if contact_state == 0:
                    # Ignorant meets spreader: become spreader with prob lam
                    if rng.random() < lam:
                        new_states[contact] = 1
                elif contact_state == 1 or contact_state == 2:
                    # Spreader meets spreader/stifler: become stifler with prob mu
                    if rng.random() < mu:
                        new_states[sp] = 2
            states = new_states

        final_ignorant = states.count(0)
        final_spreader = states.count(1)
        final_stifler = states.count(2)

        diffusion_score = (n_nodes - final_ignorant) / n_nodes
        ghibah_score = diffusion_score  # harm metric

        return {
            "final_ignorant": final_ignorant,
            "final_spreader": final_spreader,
            "final_stifler": final_stifler,
            "diffusion_score": diffusion_score,
            "ghibah_score": ghibah_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: no spreading (lam=0) → only initial spreaders change
        r1 = self.compute({
            "n_nodes": 20, "initial_spreaders": 2,
            "spread_rate": 0.0, "forget_rate": 0.0, "n_steps": 10,
        })
        checks.append({
            "name": "no_spread",
            "passed": r1["final_ignorant"] >= 18,
            "detail": "Zero spread rate prevents diffusion",
        })

        # Check 2: high spread rate → lower final_ignorant
        r2 = self.compute({
            "n_nodes": 50, "initial_spreaders": 5,
            "spread_rate": 0.9, "forget_rate": 0.1, "n_steps": 100, "seed": 1,
        })
        r3 = self.compute({
            "n_nodes": 50, "initial_spreaders": 5,
            "spread_rate": 0.0, "forget_rate": 0.1, "n_steps": 100, "seed": 1,
        })
        checks.append({
            "name": "high_spread_more_diffusion",
            "passed": r2["final_ignorant"] <= r3["final_ignorant"],
            "detail": "High spread rate reduces ignorant count",
        })

        # Check 3: ghibah_score in [0, 1]
        checks.append({
            "name": "score_range",
            "passed": 0.0 <= r2["ghibah_score"] <= 1.0,
            "detail": "Ghibah score is in valid range",
        })

        # Check 4: islamic source present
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
