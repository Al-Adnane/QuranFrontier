"""Primon gas: the Euler product identity, its bounds, and the spectral profile."""
from __future__ import annotations

import math

import pytest

from .primon_gas import (SpectralProfile, euler_tail_bound, heat_capacity,
                         hagedorn, internal_energy, log_zeta_euler,
                         log_zeta_truncated, primes_upto)
from .tier_a_profiles import _factor, prime_multiset


def test_primes_upto_known_prefix():
    assert primes_upto(30) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    assert primes_upto(1) == []


def test_euler_product_equals_zeta():
    """∏_p (1 − p^{−β})^{−1} = ζ(β), checked against ζ(2) and ζ(3) to high accuracy."""
    primes = primes_upto(2_000_000)          # tail ≤ 5e-7 in log Z at β = 2
    for beta, expected in ((2.0, math.pi ** 2 / 6), (3.0, 1.2020569031595942)):
        got = math.exp(log_zeta_euler(beta, primes))
        assert abs(got - expected) / expected < 1e-6


def test_tail_bound_is_actually_an_upper_bound():
    """The rigorous tail bound must dominate the true remainder, not merely correlate."""
    beta, p_max = 1.5, 10_000
    truncated = log_zeta_truncated(beta, p_max)
    reference = log_zeta_truncated(beta, 2_000_000)   # much longer product
    true_tail = reference["logZ"] - truncated["logZ"]
    assert true_tail >= 0
    assert true_tail <= truncated["tailBound"]


def test_euler_product_rejects_beta_at_or_below_one():
    with pytest.raises(ValueError):
        log_zeta_euler(1.0, [2, 3, 5])
    with pytest.raises(ValueError):
        euler_tail_bound(1.0, 100)


def test_thermodynamics_are_finite_and_positive():
    primes = primes_upto(50_000)
    for beta in (1.2, 2.0):
        assert internal_energy(beta, primes) > 0
        assert heat_capacity(beta, primes) > 0
    # C grows as β → 1⁺: the Hagedorn divergence
    assert heat_capacity(1.01, primes) > heat_capacity(1.5, primes)


def test_hagedorn_is_the_simple_pole_not_kt():
    h = hagedorn()
    assert h["betaCritical"] == 1.0
    assert "Hagedorn" in h["kind"]
    assert "NOT" in h["kind"]


# ---- the finite spectrum -------------------------------------------------
def test_finite_spectrum_has_no_pole_and_decays_monotonically():
    """A finite bosonic spectrum has no Hagedorn pole and no interior heat-capacity
    peak: C decreases from M (as β → 0) to 0 (as β → ∞)."""
    prof = SpectralProfile([2, 2, 3, 5, 7])
    total = 5
    assert prof.heat_capacity(1e-4) == pytest.approx(total, rel=1e-2)
    prev = prof.heat_capacity(1e-4)
    for beta in (0.01, 0.1, 0.5, 1.0, 3.0, 10.0):
        cur = prof.heat_capacity(beta)
        assert cur <= prev + 1e-12, "C must be non-increasing"
        prev = cur
    assert prof.heat_capacity(50.0) < 1e-3
    half = prof.half_decay_beta()
    assert prof.heat_capacity(half) == pytest.approx(total / 2, rel=1e-6)
    s = prof.summary()
    assert s["hasHagedornPole"] is False
    # log Z is finite at β = 1 even though the prime gas diverges there
    assert math.isfinite(prof.log_partition(1.0))


def test_profile_of_all_primes_once_matches_prime_zeta():
    """If the spectrum were every prime once (a truncated ideal gas), D(s) must equal
    the prime zeta function, which is recoverable from log ζ via Möbius inversion."""
    primes = primes_upto(20_000)
    prof = SpectralProfile(primes)
    s = 2.0
    mobius = {1: 1, 2: -1, 3: -1, 5: -1, 6: 1, 7: -1, 10: 1, 11: -1, 13: -1,
              14: 1, 15: 1, 17: -1, 19: -1, 21: 1, 22: 1, 23: -1, 26: 1,
              29: -1, 30: -1, 31: -1}
    prime_zeta = sum(mu / k * math.log(expected_zeta(k * s))
                     for k, mu in mobius.items())
    assert prof.dirichlet(s) == pytest.approx(prime_zeta, abs=2e-3)


def expected_zeta(s: float) -> float:
    """ζ(s) for s > 1 by Euler–Maclaurin (no scipy dependency in the test)."""
    n_terms = 10_000
    total = sum(n ** -s for n in range(1, n_terms + 1))
    total += n_terms ** (1 - s) / (s - 1) - 0.5 * n_terms ** -s
    return total


def test_log_partition_equals_the_direct_euler_product():
    mults = {2: 2, 3: 1, 5: 3}
    levels = [n for n, m in mults.items() for _ in range(m)]
    prof = SpectralProfile(levels)
    beta = 1.3
    direct = sum(m * -math.log1p(-p ** -beta) for p, m in mults.items())
    assert prof.log_partition(beta) == pytest.approx(direct, rel=1e-10)


def test_factor_and_prime_multiset():
    assert _factor(490) == [2, 5, 7, 7]
    assert _factor(19) == [19]
    assert _factor(16) == [2, 2, 2, 2]
    assert prime_multiset([4, 6, 1]) == {2: 3, 3: 1}   # 1 contributes nothing


def test_spectral_profile_rejects_degenerate_levels():
    with pytest.raises(ValueError):
        SpectralProfile([1, 2])
