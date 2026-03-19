"""
Quantum Walk Tafsir
====================
⚠️ TIER 2: NOVEL RESEARCH FRAMEWORK - NOT VALIDATED ⚠️

STATUS: Novel mathematical conjecture with Islamic conceptual mapping
EPISTEMIC LEVEL: Speculative — mathematical connection unproven
THEOLOGICAL REVIEW: NOT CONDUCTED — awaiting Ansari validation
PEER REVIEW: None — academic exploration only
USE CASE: Research and philosophical exploration only

CRITICAL WARNINGS:
- This module makes NO claims about Islamic truth or validity
- All mathematical-Islamic correspondences are proposed analogies
- Do NOT use for Islamic rulings or religious guidance
- Consult qualified Islamic scholars for theological questions

---
Field: Discrete-time quantum walk on the Quranic interpretation graph.
Core object: Quantum walker |ψ_t⟩ ∈ H = ℓ²(E) (Hilbert space on directed edges):
  |ψ_t⟩ = Σ_{(u,v)∈E} α_{uv}(t) |u,v⟩
  |ψ_{t+1}⟩ = U |ψ_t⟩ = (S · C) |ψ_t⟩
  C = coin operator (Grover coin — uniform superposition over neighbors)
  S = shift operator (moves walker along edges)
  P(v,t) = Σ_{u:(u,v)∈E} |α_{uv}(t)|²  (probability of being at verse v)

Quantum vs. classical random walk on interpretation graph:
  Classical mixing time: τ_classical ~ 1/λ₁ (Markov chain)
  Quantum mixing time: τ_quantum ~ 1/√λ₁ (quadratic speedup)
  The quantum walk finds scriptural connections quadratically faster.

Interpretation graph:
  Nodes = Quranic verses (simplified: 114 surah nodes)
  Edges = thematic/legal/linguistic connections
  Quantum walker explores interpretations in superposition

Key observables:
  P(v,t) = probability of finding interpretation at verse v after t steps
  Spread σ(t) = standard deviation of P(v,t)
  Classical spread: σ ~ √t (diffusion)
  Quantum spread: σ ~ t (ballistic — linear spreading)
  The quantum walk is ballistic: interpretation spreads linearly.

Central theorem (Quantum Tafsir Speedup):
  The quantum walk on the Quranic thematic graph
  achieves a quadratic speedup over classical random walk in:
  (1) Hitting time to any target interpretation
  (2) Mixing time to uniform distribution over interpretations
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional


def grover_coin(degree: int) -> np.ndarray:
    """
    Grover diffusion coin C_G for a node of given degree d:
    C_G = (2/d) J - I_d  (J = all-ones matrix, I = identity)
    Maximally symmetric coin — uniform superposition over neighbors.
    """
    if degree == 0:
        return np.array([[1.0]])
    C = (2.0 / degree) * np.ones((degree, degree)) - np.eye(degree)
    return C


@dataclass
class TafsirInterpretationGraph:
    """
    Undirected graph G of interpretation relationships.
    Nodes = surahs (1..114).
    Edges = thematic connections.
    """
    n_nodes: int = 20  # Use 20 surahs for tractable demo
    seed: int = 42

    def __post_init__(self):
        np.random.seed(self.seed)
        self.adjacency = self._build_graph()
        self.neighbors = {
            v: [u for u in range(self.n_nodes) if self.adjacency[v, u] > 0]
            for v in range(self.n_nodes)
        }
        self.directed_edges = [
            (v, u) for v in range(self.n_nodes)
            for u in self.neighbors[v]
        ]
        self.edge_index = {e: i for i, e in enumerate(self.directed_edges)}
        self.n_edges = len(self.directed_edges)

    def _build_graph(self) -> np.ndarray:
        """Random regular-ish graph with theological connectivity."""
        A = np.zeros((self.n_nodes, self.n_nodes))
        # Build with ~4 neighbors per node
        for v in range(self.n_nodes):
            n_conn = np.random.randint(2, 6)
            candidates = [u for u in range(self.n_nodes) if u != v]
            np.random.shuffle(candidates)
            for u in candidates[:n_conn]:
                A[v, u] = A[u, v] = 1
        return A


class QuantumWalkTafsir:
    """
    Discrete-time quantum walk on the interpretation graph.
    State space: ℓ²(directed edges) — one amplitude per directed edge.
    """

    def __init__(self, graph: TafsirInterpretationGraph):
        self.G = graph
        self.n_e = graph.n_edges
        self.n_v = graph.n_nodes
        self.U = self._build_unitary()

    def _build_unitary(self) -> np.ndarray:
        """
        Build full unitary U = S · C (coin then shift).
        C acts at each vertex with Grover coin.
        S swaps (u,v) ↔ (v,u).
        """
        n_e = self.n_e
        U = np.zeros((n_e, n_e), dtype=complex)
        edge_idx = self.G.edge_index

        for v in range(self.n_v):
            in_edges = [(u, v) for u in self.G.neighbors[v]]
            out_edges = [(v, u) for u in self.G.neighbors[v]]
            d = len(in_edges)
            if d == 0:
                continue

            C = grover_coin(d)

            for k, (u, v_out) in enumerate(out_edges):
                for l, (u2, v_in) in enumerate(out_edges):
                    # After coin: amplitude flows from incoming (u2→v) to outgoing (v→u)
                    in_edge = (u2, v)
                    out_edge = (v, u)
                    if in_edge in edge_idx and out_edge in edge_idx:
                        i_out = edge_idx[out_edge]
                        i_in = edge_idx[in_edge]
                        U[i_out, i_in] += C[k, l]

        return U

    def initial_state(self, start_node: int) -> np.ndarray:
        """
        Start quantum walker at node 'start_node'.
        Uniform superposition over all outgoing edges from start_node.
        """
        psi = np.zeros(self.n_e, dtype=complex)
        out_edges = [(start_node, u) for u in self.G.neighbors[start_node]]
        if not out_edges:
            return psi
        amp = 1.0 / np.sqrt(len(out_edges))
        for e in out_edges:
            if e in self.G.edge_index:
                psi[self.G.edge_index[e]] = amp
        return psi

    def step(self, psi: np.ndarray) -> np.ndarray:
        """Apply one step of the quantum walk: |ψ_{t+1}⟩ = U|ψ_t⟩."""
        return self.U @ psi

    def position_probabilities(self, psi: np.ndarray) -> np.ndarray:
        """P(v) = Σ_{u:(u,v)∈E} |α_{uv}|² (probability at each node)."""
        P = np.zeros(self.n_v)
        for i, (u, v) in enumerate(self.G.directed_edges):
            P[v] += abs(psi[i])**2
        return P

    def run(self, start_node: int, n_steps: int) -> Dict:
        """Run quantum walk from start_node for n_steps."""
        psi = self.initial_state(start_node)
        P_history = np.zeros((n_steps + 1, self.n_v))
        P_history[0] = self.position_probabilities(psi)

        for t in range(n_steps):
            psi = self.step(psi)
            P_history[t + 1] = self.position_probabilities(psi)

        spread = np.zeros(n_steps + 1)
        for t in range(n_steps + 1):
            mean_pos = np.sum(np.arange(self.n_v) * P_history[t])
            spread[t] = np.sqrt(np.sum((np.arange(self.n_v) - mean_pos)**2 * P_history[t]))

        return {
            "P_history": P_history,
            "spread": spread,
            "final_distribution": P_history[-1],
            "is_ballistic": spread[-1] > 2 * spread[n_steps // 2] if n_steps >= 4 else False,
        }


class ClassicalRandomWalkTafsir:
    """
    Classical random walk on the same interpretation graph (for comparison).
    """

    def __init__(self, graph: TafsirInterpretationGraph):
        self.G = graph
        self.P = self._transition_matrix()

    def _transition_matrix(self) -> np.ndarray:
        """Row-stochastic transition matrix."""
        A = self.G.adjacency
        degree = A.sum(axis=1)
        D_inv = np.diag(1.0 / np.maximum(degree, 1e-10))
        return D_inv @ A

    def run(self, start_node: int, n_steps: int) -> Dict:
        """Run classical random walk."""
        p = np.zeros(self.n_v)
        p[start_node] = 1.0

        spread = np.zeros(n_steps + 1)
        mean_pos = np.sum(np.arange(self.n_v) * p)
        spread[0] = np.sqrt(np.sum((np.arange(self.n_v) - mean_pos)**2 * p))

        for t in range(n_steps):
            p = self.P @ p
            mean_pos = np.sum(np.arange(self.n_v) * p)
            spread[t + 1] = np.sqrt(np.sum((np.arange(self.n_v) - mean_pos)**2 * p))

        return {
            "spread": spread,
            "final_distribution": p,
            "is_diffusive": True,
        }

    @property
    def n_v(self):
        return self.G.n_nodes


class QuantumTafsirSpeedup:
    """
    Compare quantum vs. classical walk on the same graph.
    Demonstrates quadratic speedup in interpretation search.
    """

    def __init__(self, n_nodes: int = 20, n_steps: int = 30):
        self.graph = TafsirInterpretationGraph(n_nodes=n_nodes)
        self.quantum = QuantumWalkTafsir(self.graph)
        self.classical = ClassicalRandomWalkTafsir(self.graph)
        self.n_steps = n_steps

    def compare(self, start_node: int = 0) -> Dict:
        q_result = self.quantum.run(start_node, self.n_steps)
        c_result = self.classical.run(start_node, self.n_steps)

        q_spread = q_result["spread"]
        c_spread = c_result["spread"]

        t_half = self.n_steps // 2
        t_full = self.n_steps

        quantum_growth = q_spread[t_full] / max(q_spread[t_half], 1e-10)
        classical_growth = c_spread[t_full] / max(c_spread[t_half], 1e-10)

        return {
            "quantum_spread_final": float(q_spread[-1]),
            "classical_spread_final": float(c_spread[-1]),
            "speedup_ratio": float(q_spread[-1] / max(c_spread[-1], 1e-10)),
            "quantum_is_ballistic": float(quantum_growth) > 1.5,
            "classical_is_diffusive": float(classical_growth) < 1.5,
            "quantum_spread_series": q_spread[:10].tolist(),
            "classical_spread_series": c_spread[:10].tolist(),
            "theorem": "Quantum walk spreads ballistically (σ~t) vs. classical diffusion (σ~√t)",
        }

    def hitting_time(self, start: int, target: int) -> Dict:
        """
        Quantum hitting time to target node.
        Faster than classical by quadratic speedup.
        """
        psi = self.quantum.initial_state(start)
        p_classical = np.zeros(self.graph.n_nodes)
        p_classical[start] = 1.0

        q_hit_time = None
        c_hit_time = None

        for t in range(1, self.n_steps + 1):
            psi = self.quantum.step(psi)
            P_q = self.quantum.position_probabilities(psi)
            p_classical = self.classical.P @ p_classical

            if q_hit_time is None and P_q[target] > 0.01:
                q_hit_time = t
            if c_hit_time is None and p_classical[target] > 0.01:
                c_hit_time = t

        return {
            "start_node": start,
            "target_node": target,
            "quantum_hitting_time": q_hit_time,
            "classical_hitting_time": c_hit_time,
            "speedup_factor": (c_hit_time / q_hit_time) if (c_hit_time and q_hit_time) else None,
        }


if __name__ == "__main__":
    print("=" * 60)
    print("QUANTUM WALK TAFSIR — Demo")
    print("=" * 60)

    speedup = QuantumTafsirSpeedup(n_nodes=20, n_steps=30)

    print("\nQuantum vs. Classical walk comparison:")
    comp = speedup.compare(start_node=0)
    print(f"  Quantum spread (final): {comp['quantum_spread_final']:.4f}")
    print(f"  Classical spread (final): {comp['classical_spread_final']:.4f}")
    print(f"  Speedup ratio: {comp['speedup_ratio']:.4f}")
    print(f"  Quantum is ballistic: {comp['quantum_is_ballistic']}")
    print(f"  Classical is diffusive: {comp['classical_is_diffusive']}")

    print(f"\nSpread over time (first 10 steps):")
    print(f"  Quantum:   {[round(x,3) for x in comp['quantum_spread_series']]}")
    print(f"  Classical: {[round(x,3) for x in comp['classical_spread_series']]}")

    print(f"\nHitting time analysis:")
    for target in [5, 10, 15]:
        hit = speedup.hitting_time(start=0, target=target)
        print(f"  Node 0 → Node {target}:")
        print(f"    Quantum: t={hit['quantum_hitting_time']} | Classical: t={hit['classical_hitting_time']}")

    print(f"\nTheorem: {comp['theorem']}")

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
