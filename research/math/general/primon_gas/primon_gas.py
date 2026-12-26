"""Primon gas: the Euler product ζ(β) = ∏_p (1 − p^{−β})^{−1}.

The identity is exact for β > 1: the Euler product over primes equals the Riemann
zeta function, which is the grand partition function of free bosons with one species
per prime and energies E_p = log p (Julia 1990; Spector 1990). The pole at β = 1 is a
Hagedorn singularity of that gas.

This module implements the identity with an explicit truncation error bound, its
thermodynamic observables, and a generalisation to an arbitrary integer multiset
(the "spectral profile"). The profile is what lets the same machinery be applied to
data: a finite multiset of levels has NO Hagedorn pole, only a Schottky peak in the
heat capacity, and the module proves and reports that difference instead of
pretending every dataset has a phase transition.
"""
from __future__ import annotations

from math import log, log1p
from typing import Dict, Iterable, List, Optional


# ---------------------------------------------------------------------------
# The exact primon gas (infinite prime spectrum)
# ---------------------------------------------------------------------------

def primes_upto(n: int) -> List[int]:
    """All primes ≤ n (simple sieve)."""
    if n < 2:
        return []
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
    return [i for i in range(n + 1) if sieve[i]]


def log_zeta_euler(beta: float, primes: Iterable[int]) -> float:
    """log ∏_p (1 − p^{−β})^{−1} = −Σ_p log(1 − p^{−β}) over the given primes."""
    if beta <= 1:
        raise ValueError("the Euler product converges only for beta > 1")
    return -sum(log1p(-p ** (-beta)) for p in primes)


def euler_tail_bound(beta: float, p_max: int) -> float:
    """Rigorous bound on the log-product tail beyond p_max, for beta > 1.

    For p ≥ 2 and β > 1, −log(1 − p^{−β}) = Σ_k p^{−kβ}/k ≤ p^{−β}/(1 − p^{−β}) ≤ 2 p^{−β}
    (since p^{−β} ≤ 1/2). Summing over all integers n > p_max instead of just primes:
    Σ_{n>p_max} n^{−β} ≤ ∫_{p_max}^{∞} x^{−β} dx = p_max^{1−β}/(β − 1).
    So the tail is at most 2 · p_max^{1−β}/(β − 1).
    """
    if beta <= 1:
        raise ValueError("no finite bound: the product diverges at beta = 1")
    return 2.0 * p_max ** (1 - beta) / (beta - 1)


def log_zeta_truncated(beta: float, p_max: int) -> Dict[str, float]:
    """The Euler product to p_max, with its rigorous tail bound."""
    primes = primes_upto(p_max)
    value = log_zeta_euler(beta, primes)
    return {"logZ": value, "tailBound": euler_tail_bound(beta, p_max),
            "primesUsed": len(primes), "pMax": p_max, "beta": beta}


def internal_energy(beta: float, primes: Iterable[int]) -> float:
    """U(β) = −∂_β log Z = Σ_p (log p) / (p^β − 1)."""
    return sum(log(p) / (p ** beta - 1) for p in primes)


def heat_capacity(beta: float, primes: Iterable[int]) -> float:
    """C(β) = β² ∂²_β log Z = β² Σ_p (log p)² p^β / (p^β − 1)²."""
    return beta ** 2 * sum(
        log(p) ** 2 * p ** beta / (p ** beta - 1) ** 2 for p in primes)


def hagedorn() -> Dict[str, object]:
    """The one exact critical point of the primon gas."""
    return {"betaCritical": 1.0, "temperatureCritical": 1.0,
            "kind": "Hagedorn pole (simple pole of zeta), NOT a "
                    "Kosterlitz-Thouless essential singularity",
            "reason": "Σ_p 1/p diverges, so the boson gas has finite "
                      "maximal temperature T = 1"}


# ---------------------------------------------------------------------------
# The spectral profile (general integer multiset)
# ---------------------------------------------------------------------------

class SpectralProfile:
    """Z(β) = ∏_n (1 − n^{−β})^{−m_n} for an integer multiset {n with multiplicity m_n}.

    Equivalently log Z(β) = Σ_{k≥1} D(kβ)/k with D(s) = Σ_n m_n n^{−s}.

    Proposition. For a FINITE multiset, D is entire and log Z is analytic on β > 0;
    the only singularity is at β = 0, where log Z ≈ M·log(1/β) with M = Σ m_n.
    Hence a finite dataset has no Hagedorn pole and no phase transition. Its heat
    capacity C(β) = β² Σ_n m_n (ln n)² x/(1−x)² (x = n^{−β}) decreases monotonically
    from C(0⁺) = M to C(∞) = 0: each bosonic mode contributes f(β ln n) with
    f(y) = y²e^{−y}/(1−e^{−y})², which is decreasing, so there is no interior peak at
    all. A pole at β = c > 0 requires an infinite spectrum with a singularity of D at
    s = c (the prime gas is the case D = prime zeta, singular at s = 1).
    """

    def __init__(self, levels: Iterable[int], name: str = "spectrum",
                 source: Optional[str] = None):
        mult: Dict[int, int] = {}
        for n in levels:
            if int(n) < 2:
                raise ValueError("levels must be integers ≥ 2")
            mult[int(n)] = mult.get(int(n), 0) + 1
        self.mults = dict(sorted(mult.items()))
        self.name = name
        self.source = source

    # -- the Dirichlet series and its derivatives -------------------------
    def dirichlet(self, s: float) -> float:
        return sum(m * n ** (-s) for n, m in self.mults.items())

    def dirichlet_derivative(self, s: float) -> float:
        return -sum(m * log(n) * n ** (-s) for n, m in self.mults.items())

    def dirichlet_second(self, s: float) -> float:
        return sum(m * log(n) ** 2 * n ** (-s) for n, m in self.mults.items())

    # -- the partition function and observables (exact direct sums) ------
    def log_partition(self, beta: float) -> float:
        if beta <= 0:
            raise ValueError("beta must be positive")
        return -sum(m * log1p(-n ** (-beta)) for n, m in self.mults.items())

    def energy(self, beta: float) -> float:
        return sum(m * log(n) / (n ** beta - 1) for n, m in self.mults.items())

    def heat_capacity(self, beta: float) -> float:
        total = 0.0
        for n, m in self.mults.items():
            x = n ** (-beta)
            total += m * log(n) ** 2 * x / (1 - x) ** 2
        return beta ** 2 * total

    def half_decay_beta(self, lo: float = 1e-4, hi: float = 1e4) -> float:
        """β where C(β) = M/2 (C decreases monotonically from M to 0).

        This is the only well-defined scale of a finite bosonic spectrum: there is no
        peak to locate. Bisection is safe because C is monotone.
        """
        target = sum(self.mults.values()) / 2
        for _ in range(200):
            mid = (lo + hi) / 2
            if self.heat_capacity(mid) > target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    def summary(self) -> Dict[str, object]:
        half = self.half_decay_beta()
        levels = len(self.mults)
        total = sum(self.mults.values())
        return {
            "name": self.name,
            "source": self.source,
            "distinctLevels": levels,
            "levelsWithMultiplicity": total,
            "minLevel": min(self.mults),
            "maxLevel": max(self.mults),
            "M1": sum(m * log(n) for n, m in self.mults.items()),
            "M2": sum(m * log(n) ** 2 for n, m in self.mults.items()),
            "D_at_1": self.dirichlet(1.0),
            "betaHalf": half,
            "heatCapacityAtZero": total,
            "hasHagedornPole": False,
            "note": "finite spectrum: log Z is analytic on β > 0 (no phase "
                    "transition); C decreases monotonically from M to 0, so "
                    "there is no interior peak",
        }


def primon_gas_profile(max_prime: int = 2000) -> Dict[str, object]:
    """The exact prime gas, evaluated for the report, with rigorous bounds."""
    primes = primes_upto(max_prime)
    rows = []
    for beta in (1.01, 1.05, 1.1, 1.2, 1.5, 2.0, 3.0):
        t = log_zeta_truncated(beta, max_prime)
        rows.append({"beta": beta, "logZ": t["logZ"],
                     "tailBound": t["tailBound"],
                     "energy": internal_energy(beta, primes),
                     "heatCapacity": heat_capacity(beta, primes)})
    return {"maxPrime": max_prime, "primesUsed": len(primes),
            "hagedorn": hagedorn(), "rows": rows}
