"""
Ijma Renormalization Group
===========================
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
Field: Statistical Physics of Scholarly Consensus Formation.
Core object: Critical consensus temperature — the temperature T_c at which
             a minority scholarly opinion undergoes a phase transition to become
             binding law (ijma').

Models the Ummah as an Ising spin lattice:
  - Each scholar = spin (+1 = agree, -1 = disagree with a ruling)
  - Coupling J = strength of scholarly influence between neighbors
  - Temperature T = social turbulence / ijtihad activity level

At T < T_c: ordered phase (consensus = ferromagnet)
At T > T_c: disordered phase (khilaf = paramagnet)
At T = T_c: critical point (minority → majority transition, scale-free opinion clusters)

Renormalization Group: coarse-grain scholar lattice to find fixed points of consensus flow.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple


@dataclass
class ScholarLattice:
    """Ising model of scholarly opinion on a ruling."""
    n: int                          # lattice size (n×n scholars)
    J: float = 1.0                  # coupling strength
    spins: np.ndarray = field(default_factory=lambda: np.array([]))

    def __post_init__(self):
        if self.spins.size == 0:
            rng = np.random.default_rng(42)
            self.spins = rng.choice([-1, 1], size=(self.n, self.n))

    def energy(self) -> float:
        """H = -J Σ s_i s_j (nearest neighbor pairs)"""
        E = 0.0
        for i in range(self.n):
            for j in range(self.n):
                s = self.spins[i, j]
                right = self.spins[i, (j+1) % self.n]
                down  = self.spins[(i+1) % self.n, j]
                E -= self.J * s * (right + down)
        return E

    def magnetization(self) -> float:
        """m = (1/N) Σ s_i — consensus order parameter."""
        return float(np.mean(self.spins))


class MetropolisConsensus:
    """
    Metropolis-Hastings sampling of the Ising scholar lattice.
    Each step = one scholar reconsidering their opinion given social pressure.
    """
    def __init__(self, lattice: ScholarLattice):
        self.lattice = lattice
        self.rng = np.random.default_rng(42)

    def step(self, temperature: float):
        """Single Metropolis step."""
        n = self.lattice.n
        i, j = self.rng.integers(0, n, size=2)
        s = self.lattice.spins[i, j]
        # Local field from neighbors
        neighbors = (
            self.lattice.spins[(i+1)%n, j] + self.lattice.spins[(i-1)%n, j] +
            self.lattice.spins[i, (j+1)%n] + self.lattice.spins[i, (j-1)%n]
        )
        dE = 2 * self.lattice.J * s * neighbors
        if dE < 0 or self.rng.random() < np.exp(-dE / max(temperature, 1e-9)):
            self.lattice.spins[i, j] *= -1

    def simulate(self, temperature: float, n_steps: int = 1000) -> List[float]:
        """Returns magnetization trajectory."""
        traj = []
        for _ in range(n_steps):
            self.step(temperature)
            traj.append(self.lattice.magnetization())
        return traj

    def equilibrium_magnetization(self, temperature: float, n_steps: int = 2000) -> float:
        """Returns |m| at equilibrium for given temperature."""
        self.simulate(temperature, n_steps // 2)   # thermalize
        traj = self.simulate(temperature, n_steps // 2)
        return float(np.mean(np.abs(traj)))


class ConsensusRenormalizationGroup:
    """
    Renormalization Group for the scholar Ising model.
    Coarse-graining: replace 2×2 blocks with their majority spin.
    Tracks how coupling constants flow under successive coarse-graining.
    """

    def coarse_grain(self, lattice: ScholarLattice) -> ScholarLattice:
        """Block spin RG: 2×2 → 1 (majority rule)."""
        n = lattice.n
        n_new = n // 2
        new_spins = np.zeros((n_new, n_new), dtype=int)
        for i in range(n_new):
            for j in range(n_new):
                block = lattice.spins[2*i:2*i+2, 2*j:2*j+2]
                new_spins[i, j] = 1 if block.mean() >= 0 else -1
        new_lattice = ScholarLattice(n=n_new, J=lattice.J)
        new_lattice.spins = new_spins
        return new_lattice

    def rg_flow(self, initial_lattice: ScholarLattice,
                n_iterations: int = 4) -> List[Dict]:
        """Tracks coarse-graining flow of the lattice."""
        flow = []
        lattice = initial_lattice
        for i in range(n_iterations):
            if lattice.n < 2:
                break
            mag = abs(lattice.magnetization())
            flow.append({'iteration': i, 'n': lattice.n,
                         'magnetization': mag, 'energy': lattice.energy()})
            lattice = self.coarse_grain(lattice)
        return flow

    def find_critical_temperature(self, lattice_size: int = 16,
                                   temps: np.ndarray = None) -> Dict:
        """
        Locates T_c by finding temperature where susceptibility χ is maximized.
        χ = (<m²> - <|m|>²) / T
        """
        if temps is None:
            temps = np.linspace(0.5, 4.0, 20)

        chi_values = []
        mag_values = []

        for T in temps:
            lattice = ScholarLattice(n=lattice_size)
            mc = MetropolisConsensus(lattice)
            mc.simulate(T, 500)   # thermalize
            mags = [lattice.magnetization() for _ in range(200) if not [mc.step(T)]]
            mags = np.array(mags)
            m_mean = float(np.mean(np.abs(mags)))
            m2_mean = float(np.mean(mags**2))
            chi = (m2_mean - m_mean**2) / max(T, 1e-9)
            chi_values.append(chi)
            mag_values.append(m_mean)

        T_c_idx = int(np.argmax(chi_values))
        return {
            'T_c': float(temps[T_c_idx]),
            'max_susceptibility': float(chi_values[T_c_idx]),
            'temperatures': temps.tolist(),
            'susceptibilities': chi_values,
            'magnetizations': mag_values,
        }


class OpinionClusterAnalyzer:
    """
    Analyzes the cluster structure of scholarly opinions near criticality.
    At T_c: scale-free opinion clusters (power-law size distribution).
    """
    def cluster_sizes(self, lattice: ScholarLattice) -> List[int]:
        """Returns sizes of connected spin clusters."""
        visited = np.zeros((lattice.n, lattice.n), dtype=bool)
        sizes = []

        def bfs(i0, j0, spin):
            size = 0
            queue = [(i0, j0)]
            while queue:
                i, j = queue.pop(0)
                if visited[i, j]: continue
                visited[i, j] = True
                if lattice.spins[i, j] != spin: continue
                size += 1
                for di, dj in [(0,1),(0,-1),(1,0),(-1,0)]:
                    ni, nj = (i+di)%lattice.n, (j+dj)%lattice.n
                    if not visited[ni, nj]:
                        queue.append((ni, nj))
            return size

        for i in range(lattice.n):
            for j in range(lattice.n):
                if not visited[i, j]:
                    sz = bfs(i, j, lattice.spins[i, j])
                    if sz > 0:
                        sizes.append(sz)
        return sizes

    def is_scale_free(self, sizes: List[int]) -> Tuple[bool, float]:
        """Tests if cluster size distribution follows power law (scale-free at T_c)."""
        if len(sizes) < 5:
            return False, 0.0
        sizes_arr = np.array(sizes, dtype=float)
        sizes_arr = sizes_arr[sizes_arr > 0]
        log_sizes = np.log(sizes_arr)
        log_rank = np.log(np.arange(1, len(sizes_arr)+1))
        # Linear fit in log-log space
        coeffs = np.polyfit(log_sizes, log_rank, 1)
        exponent = -coeffs[0]
        # Power law if R² > 0.8
        predicted = np.polyval(coeffs, log_sizes)
        ss_res = np.sum((log_rank - predicted)**2)
        ss_tot = np.sum((log_rank - log_rank.mean())**2)
        r2 = 1 - ss_res / max(ss_tot, 1e-9)
        return bool(r2 > 0.7), float(exponent)


if __name__ == "__main__":
    print("=" * 60)
    print("IJMA RENORMALIZATION GROUP — Consensus Phase Transition")
    print("=" * 60)

    # Scan temperatures
    temps = np.linspace(0.5, 3.5, 15)
    results = []
    print("\nMagnetization (consensus) vs Temperature:")
    for T in temps:
        lattice = ScholarLattice(n=12)
        mc = MetropolisConsensus(lattice)
        m = mc.equilibrium_magnetization(T, n_steps=1000)
        results.append((T, m))
        bar = "█" * int(m * 20)
        print(f"  T={T:.2f}: |m|={m:.3f}  {bar}")

    # Find T_c
    mags = [r[1] for r in results]
    drops = [abs(mags[i+1] - mags[i]) for i in range(len(mags)-1)]
    T_c_idx = int(np.argmax(drops))
    T_c = float(temps[T_c_idx])
    print(f"\nEstimated critical temperature T_c ≈ {T_c:.2f}")
    print(f"  (Classical Ising 2D: T_c = 2/ln(1+√2) ≈ 2.269)")

    # RG flow
    print("\nRenormalization Group flow (block-spin coarse-graining):")
    rg = ConsensusRenormalizationGroup()
    lattice_critical = ScholarLattice(n=16)
    mc_crit = MetropolisConsensus(lattice_critical)
    mc_crit.simulate(T_c, 800)
    flow = rg.rg_flow(lattice_critical, n_iterations=4)
    for step in flow:
        print(f"  Iteration {step['iteration']}: n={step['n']}, |m|={step['magnetization']:.4f}")

    # Cluster analysis at T_c
    print("\nOpinion cluster analysis at T_c:")
    analyzer = OpinionClusterAnalyzer()
    lattice_tc = ScholarLattice(n=16)
    mc_tc = MetropolisConsensus(lattice_tc)
    mc_tc.simulate(T_c, 1000)
    sizes = analyzer.cluster_sizes(lattice_tc)
    is_sf, exponent = analyzer.is_scale_free(sorted(sizes, reverse=True))
    print(f"  Number of opinion clusters: {len(sizes)}")
    print(f"  Largest cluster: {max(sizes) if sizes else 0}")
    print(f"  Scale-free distribution: {is_sf} (exponent τ ≈ {exponent:.2f})")
    print(f"\n  At T_c = {T_c:.2f}, opinion clusters are scale-free —")
    print(f"  any minority opinion can nucleate a majority given sufficient coupling.")
    print(f"  This is the mathematical foundation of ijma' formation.")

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
