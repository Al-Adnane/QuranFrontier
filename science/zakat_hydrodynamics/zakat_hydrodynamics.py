"""
Zakat Hydrodynamics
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
Field: Fluid Dynamics of Islamic Economic Circulation.
Core object: Wealth viscosity field — capital modeled as a fluid
             flowing through the social wealth network.

Zakat = pump pressure forcing wealth from high-concentration nodes.
Riba (usury) = negative viscosity (wealth concentrates, flow reverses).

Reynolds number: Re = ρvL/μ
  Low Re  → laminar flow (equitable circulation)
  High Re → turbulent flow (hoarding, wealth pools)

The "spiritual drag coefficient" C_d quantifies resistance to wealth circulation
from non-Islamic financial practices.
"""

import numpy as np
import networkx as nx
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional


@dataclass
class WealthNode:
    id: str
    wealth: float           # current wealth (fluid "pressure")
    zakat_rate: float = 0.025  # 2.5% annual zakat
    is_nisab_above: bool = True  # above minimum threshold


class WealthFluidNetwork:
    """
    Models wealth as a viscous fluid on a social network.
    Navier-Stokes simplified: 1D steady Poiseuille flow on each edge.

    Flow rate Q = (ΔP) / R   where R = viscosity * length / area
    ΔP = pressure difference (wealth gradient between nodes)
    """
    def __init__(self):
        self.G = nx.DiGraph()
        self.nodes: Dict[str, WealthNode] = {}

    def add_node(self, node: WealthNode):
        self.nodes[node.id] = node
        self.G.add_node(node.id, wealth=node.wealth)

    def add_channel(self, from_id: str, to_id: str,
                    conductance: float = 1.0):
        """Add flow channel with given conductance (1/resistance)."""
        self.G.add_edge(from_id, to_id, conductance=conductance)

    def pressure_field(self) -> Dict[str, float]:
        """Wealth = pressure field."""
        return {nid: n.wealth for nid, n in self.nodes.items()}

    def flow_rate(self, from_id: str, to_id: str) -> float:
        """Q = conductance × ΔP"""
        edge_data = self.G.get_edge_data(from_id, to_id, default={})
        conductance = edge_data.get('conductance', 1.0)
        P_from = self.nodes[from_id].wealth if from_id in self.nodes else 0
        P_to = self.nodes[to_id].wealth if to_id in self.nodes else 0
        return conductance * (P_from - P_to)

    def reynolds_number(self, from_id: str, to_id: str,
                        density: float = 1.0, viscosity: float = 1.0,
                        length: float = 1.0) -> float:
        """Re = ρvL/μ — flow turbulence indicator."""
        Q = self.flow_rate(from_id, to_id)
        v = abs(Q)   # velocity proxy
        return float(density * v * length / max(viscosity, 1e-9))


class ZakatPumpDynamics:
    """
    Models Zakat as a pump that redistributes wealth.
    Each timestep: collect zakat from wealthy nodes, distribute to poor.
    """
    def __init__(self, network: WealthFluidNetwork):
        self.network = network

    def collect_zakat(self) -> Dict[str, float]:
        """Collect 2.5% from each node above nisab."""
        collected = {}
        for nid, node in self.network.nodes.items():
            if node.is_nisab_above and node.wealth > 0:
                zakat = node.wealth * node.zakat_rate
                node.wealth -= zakat
                collected[nid] = zakat
        return collected

    def distribute_zakat(self, pool: float,
                         recipients: List[str]) -> Dict[str, float]:
        """Distribute zakat pool equally to eligible recipients."""
        if not recipients:
            return {}
        per_recipient = pool / len(recipients)
        distribution = {}
        for rid in recipients:
            if rid in self.network.nodes:
                self.network.nodes[rid].wealth += per_recipient
                distribution[rid] = per_recipient
        return distribution

    def zakat_cycle(self) -> Dict:
        """Full zakat cycle: collect → pool → distribute."""
        collected = self.collect_zakat()
        total_pool = sum(collected.values())
        poor = [nid for nid, n in self.network.nodes.items()
                if not n.is_nisab_above]
        distribution = self.distribute_zakat(total_pool, poor)
        return {
            'collected': collected,
            'total_pool': total_pool,
            'distribution': distribution,
            'gini_reduction': self._gini_coefficient(),
        }

    def _gini_coefficient(self) -> float:
        """Gini coefficient of wealth distribution (0=equal, 1=max inequality)."""
        wealths = np.array([n.wealth for n in self.network.nodes.values()])
        if len(wealths) < 2 or wealths.sum() == 0:
            return 0.0
        wealths = np.sort(wealths)
        n = len(wealths)
        index = np.arange(1, n+1)
        return float((2 * index - n - 1) @ wealths / (n * wealths.sum()))

    def simulate(self, n_cycles: int = 20) -> List[Dict]:
        """Simulate n zakat cycles, track Gini evolution."""
        history = []
        for cycle in range(n_cycles):
            result = self.zakat_cycle()
            gini = self._gini_coefficient()
            history.append({'cycle': cycle, 'pool': result['total_pool'], 'gini': gini})
        return history


class RibaViscosityField:
    """
    Riba (usury) as negative viscosity — wealth accumulates instead of circulating.
    Anti-Zakat: riba creates wealth sinks (hoarding attractors).
    Reynolds number → turbulent when riba-dominated.
    """

    def apply_riba(self, network: WealthFluidNetwork,
                   riba_rate: float = 0.10) -> Dict[str, float]:
        """
        Apply compound interest to wealthy nodes.
        This INCREASES inequality — the opposite of zakat.
        Returns wealth gain per node.
        """
        gains = {}
        for nid, node in network.nodes.items():
            if node.is_nisab_above:
                gain = node.wealth * riba_rate
                node.wealth += gain
                gains[nid] = gain
        return gains

    def spiritual_drag_coefficient(self, network: WealthFluidNetwork,
                                   zakat_dynamics: ZakatPumpDynamics) -> float:
        """
        C_d = (work done against circulation) / (kinetic energy of flow).
        High C_d = riba-dominated (high resistance to equitable flow).
        Low C_d = zakat-dominated (low resistance, smooth circulation).
        """
        # Baseline: pure zakat circulation
        wealths_before = {nid: n.wealth for nid, n in network.nodes.items()}
        zakat_dynamics.zakat_cycle()
        wealth_flow_zakat = sum(abs(network.nodes[nid].wealth - wealths_before[nid])
                                for nid in network.nodes)

        # Restore and apply riba
        for nid, w in wealths_before.items():
            network.nodes[nid].wealth = w
        self.apply_riba(network, riba_rate=0.10)
        wealth_flow_riba = sum(abs(network.nodes[nid].wealth - wealths_before[nid])
                               for nid in network.nodes)

        # C_d = riba_accumulation / zakat_circulation
        return float(wealth_flow_riba / max(wealth_flow_zakat, 1e-9))


if __name__ == "__main__":
    print("=" * 60)
    print("ZAKAT HYDRODYNAMICS — Wealth Flow Dynamics Demo")
    print("=" * 60)

    # Build a 10-node wealth network
    network = WealthFluidNetwork()
    rng = np.random.default_rng(42)
    wealth_levels = [1000, 5000, 200, 800, 15000, 300, 2500, 7000, 100, 400]
    nisab_threshold = 500

    for i, w in enumerate(wealth_levels):
        node = WealthNode(f"H{i+1}", wealth=float(w),
                         is_nisab_above=(w > nisab_threshold))
        network.add_node(node)

    # Add economic channels
    connections = [(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,9),(0,5),(1,6),(3,8)]
    for i, j in connections:
        network.add_channel(f"H{i+1}", f"H{j+1}", conductance=rng.uniform(0.5, 2.0))

    print(f"\nInitial wealth distribution:")
    for nid, node in network.nodes.items():
        status = "Zahid" if node.is_nisab_above else "Poor"
        print(f"  {nid}: {node.wealth:>8.0f} ({status})")

    zakat_dyn = ZakatPumpDynamics(network)
    initial_gini = zakat_dyn._gini_coefficient()
    print(f"\nInitial Gini coefficient: {initial_gini:.4f}")

    # Simulate 15 zakat cycles
    history = zakat_dyn.simulate(n_cycles=15)
    print("\nZakat cycles — Gini evolution:")
    for step in history[::3]:
        bar = "█" * int(step['gini'] * 40)
        print(f"  Cycle {step['cycle']:>2}: Gini={step['gini']:.4f}  {bar}")

    final_gini = history[-1]['gini']
    print(f"\nGini reduction: {initial_gini:.4f} → {final_gini:.4f} "
          f"({(1-final_gini/initial_gini)*100:.1f}% reduction)")

    # Reynolds number (flow turbulence)
    print("\nReynolds numbers for key channels:")
    for i, j in connections[:4]:
        Re = network.reynolds_number(f"H{i+1}", f"H{j+1}", viscosity=0.5)
        flow_type = "turbulent (hoarding)" if Re > 2 else "laminar (equitable)"
        print(f"  H{i+1}→H{j+1}: Re={Re:.3f} → {flow_type}")

    # Spiritual drag coefficient (Riba vs Zakat)
    riba = RibaViscosityField()
    C_d = riba.spiritual_drag_coefficient(network, zakat_dyn)
    print(f"\nSpiritual drag coefficient C_d = {C_d:.4f}")
    print(f"  (C_d > 1: riba-dominated, C_d < 1: zakat-dominated)")
    print(f"  This network is {'RIBA-dominated' if C_d > 1 else 'ZAKAT-dominated'}")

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
